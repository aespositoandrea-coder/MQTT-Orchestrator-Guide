"""
orchestrator.py - MQTT orchestrator of a production line. It is the same for every line: to change a line, or to make a
new one, change its two JSON files and not this one.

  the scene (DFE_03_std.json)   the machines: StateChart (events and states) and properties (lot, parts, route ...)
  PAYLOAD&LINES_....json        PAYLOAD: values sent with the events. LINES: the rules, written as grafcets (IEC 60848)
                                STOP: what the machines do at the end of the lot and at a fault
  network.json                  the addresses: protocol, host and port of the broker, first part of the topics

What the scene must have: an asset "Controller" with the state "started" (Play pressed in VEB.js) and a StateChart for
every machine; if a robot has one StateChart for every joint, its property "joints" is the list of the joints.

  scene -> orchestrator   /DF/<scene>/controller/sensors    {"id": "SensorPick", "state": "Detecting"}
  orchestrator -> scene   /DF/<scene>/controller            {"to": "stB1", "event": {"type": "move", "payload": [...]}}

Usage: python orchestrator.py "../line_std/PAYLOAD&LINES_pick_and_place.json"          (pip install paho-mqtt openpyxl)
"""
import csv
import json
import math
import os
import re
import sys
import time
from functools import partial
from types import SimpleNamespace
from urllib.parse import urlsplit

import paho.mqtt.client as mqtt
from openpyxl import Workbook

NETWORK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "network.json")))
line = {}               # the file of the line: scene, PAYLOAD, LINES, STOP
assets = {}             # id of the asset -> the asset, as it is written in the scene
statecharts = {}        # id of the asset -> its StateChart
machines = {}           # id of the asset -> its machine
types = {}              # type of asset -> list of its machines; "Machine" -> all of them
grafcets = []           # the grafcets of LINES
messages = []           # the events to send
activities = []         # the rows of the Excel file: start, end, machine, activity, part
over = ""               # END or FAULT, when the line is over


# =====================================================================================================================
# 1. MACHINES - made from the scene. In the rules:
#    PP.stopped()   is PP in the state "stopped" of its StateChart?
#    PP.move()      sends to PP the event "move" of its StateChart
#    PP.parts       a property of PP
# =====================================================================================================================
def create_machine(asset):
    """an asset of the scene, with its states, events and properties ready to be used in the rules"""
    data = {**asset, **asset.get("properties", {})}
    receivers = data.get("joints", [asset["id"]])                    # who receives the events: itself, or its joints
    statechart = statecharts[receivers[0]]

    machine = SimpleNamespace()                                      # an empty object, filled in the next lines
    for state in statechart["states"]:
        setattr(machine, short(state), partial(is_in, machine, short(state)))          # PP.stopped()
    for event in events_of(statechart):
        setattr(machine, event, partial(send, machine, event))                         # PP.move()
    for name, value in data.items():
        setattr(machine, name, value)                                                  # PP.parts
    machine.receivers = receivers
    machine.state = statechart["initial"]
    machine.since = time.monotonic()                                 # when this state began
    machine.busy = 0                                                 # seconds in the state "moving"
    machine.seconds = lambda: time.monotonic() - machine.since       # how long the machine has been in this state
    return machine


def short(state):
    """the name of a state in the rules: Detecting -> detecting, moving_1 -> moving"""
    return state.lower().split("_")[0]


def is_in(machine, name):
    return short(machine.state) == name


def events_of(statechart):
    """the events that a StateChart accepts"""
    return [event for state in statechart["states"].values() for event in state.get("on", {})]


def send(machine, event, payload=[]):
    """prepares the message of an event: its values are the ones given by the rule and the ones written in PAYLOAD"""
    for receiver in machine.receivers:
        to = statecharts[receiver]["id"]
        values = list(payload)
        for message in line["PAYLOAD"]:
            if message["to"] == to and message["event"]["type"] == event:
                values += message["event"]["payload"]
        messages.append({"to": to, "event": {"type": event, "payload": values}})
    set_state(machine, "sent " + event)                              # until the scene answers with the new state


def set_state(machine, state):
    if short(machine.state) == "moving":
        machine.busy += machine.seconds()
    machine.state = state
    machine.since = time.monotonic()


# =====================================================================================================================
# 2. ROUTE OF THE AMRs - calculated from the nodes of the scene. A line without AMRs has no route
#    in the scene   nodes:  "id": "N1", "position": [1000, 0, -1548.5], "successors": ["N2"]
#                   AMRs:   "node": "Q1" (where it starts), "speed": 800 mm/s, "turnSpeed": 2.6 rad/s
#    in the rules   Controller.route["N1"] = the next node, the angle to turn and the values of the event "move"
# =====================================================================================================================
def create_route():
    """for every node: the AMR turns towards the next node, then it goes there"""
    route = {}
    for amr in types.get("AMR", []):
        path = path_from(amr.node)
        for i, id in enumerate(path):
            before, node, after = assets[path[i - 1]], assets[id], assets[path[(i + 1) % len(path)]]
            turn = rotation(node, after) - rotation(before, node)
            turn = round(math.remainder(turn, 2 * math.pi), 4)       # the shorter side: from -180 to 180 degrees
            distance = math.dist(node["position"], after["position"])
            route[id] = {"next": after["id"], "turn": turn, "payload": [
                {"variable": "start", "value": node["position"]},
                {"variable": "position", "value": after["position"]},
                {"variable": "turnTime", "value": max(1, round(abs(turn) / amr.turnSpeed * 1000))},           # ms
                {"variable": "moveTime", "value": round(distance / amr.speed * 1000)}]}                       # ms
    machines["Controller"].route = route


def path_from(start):
    """the nodes in the order of the path: from a node, following "successors", until the path comes back to it"""
    path = [start]
    after = assets[start]["successors"][0]
    while after != start:
        if after not in assets or after in path:
            sys.exit("The line does not start: the node %s has a wrong successor, %s" % (path[-1], after))
        path.append(after)
        after = assets[after].get("successors", ["none"])[0]
    return path


def rotation(start, end):
    """the rotation of an AMR that goes from a node to another (rotation 0 = it goes along the x axis)"""
    x = end["position"][0] - start["position"][0]
    z = start["position"][2] - end["position"][2]
    return math.atan2(z, x)


# =====================================================================================================================
# 3. GRAFCETS - the rules of LINES (IEC 60848). A grafcet is in one step; when the condition of a transition is true it
#    goes to the next step and does the action of that step, once. Example, the grafcet of the conveyor B1:
#       step 10   if B1.stopped() and not SensorPick.detecting()   goes to step 11 and does B1.move()
#       step 11   if B1.moving() and SensorPick.detecting()        goes to step 12 and does B1.stop()
#       step 12   if B1.stopped()                                  goes back to step 10
# =====================================================================================================================
def create_grafcets():
    """one grafcet for every row of "for": three conveyors = three grafcets with the same rules"""
    for block in line["LINES"]:
        for row in rows_of(block):
            grafcet = SimpleNamespace()
            grafcet.name = grafcet.machine = block["name"]
            for machine in list(row.values())[:1]:                   # with the first machine: "conveyor to a robot B1"
                grafcet.name += " " + machine.id
                grafcet.machine = machine.id
            grafcet.names = {**types, **machines, **row, "stop_line": stop_line}      # the names that its rules can use
            grafcet.transitions = block["transitions"]
            grafcet.steps = {step["step"]: step for step in block["steps"]}
            grafcet.row = [0, 0, "", "", ""]                         # its last row in the Excel file
            grafcet.step = None                                      # the step where the grafcet is now
            grafcet.since = time.monotonic()                         # when this step began
            for step in block["steps"]:
                if step.get("initial"):
                    grafcet.step = step["step"]
            grafcets.append(grafcet)


def rows_of(block):
    """the rows of "for", with the machines in place of their names"""
    rows = []
    if "for" not in block:                                           # no "for": only one row, empty
        rows.append({})
    elif isinstance(block["for"], dict):                             # {"amr": "AMR"}: one row for every AMR
        for name, type in block["for"].items():
            for machine in types[type]:
                rows.append({name: machine})
    else:                                                            # [{"conveyor": "B1", "sensor": "SensorPick"}, ...]
        for row in block["for"]:
            rows.append({name: machines[id] for name, id in row.items()})
    return rows


def run_grafcets():
    """one cycle, as in a PLC: first it looks at all the conditions, then it changes the steps and does the actions"""
    ready = []
    for grafcet in grafcets:
        for transition in grafcet.transitions:
            if transition["from"] == grafcet.step and is_true(transition["if"], grafcet):
                ready.append((grafcet, transition["to"]))
                break                                                # if two are true, the first one that is written

    for grafcet, step in ready:
        if not over:
            write_log("step", "%s: %s -> %s" % (grafcet.name, grafcet.step, step))
            grafcet.step = step
            grafcet.since = time.monotonic()
            exec(grafcet.steps[step].get("action", ""), grafcet.names)                 # does the action: B1.move()
            write_activity(grafcet)


def is_true(condition, grafcet):
    if "s/X" in condition:                                           # 20s/X21: in step 21 for 20 seconds
        seconds = float(condition.split("s/X")[0])
        return time.monotonic() - grafcet.since >= seconds
    return eval(condition, grafcet.names)                            # B1.stopped() and not SensorPick.detecting()


def stop_line(reason, text):
    """end of the lot (END) or fault (FAULT): the machines do what is written in STOP"""
    global over
    over = reason + " " + text
    write_log(reason, text)
    for block in line["STOP"]:
        for row in rows_of(block):
            if eval(block["if"], dict(row)):
                exec(block["action"], dict(row))


# =====================================================================================================================
# 4. CHECK - before Play: what is written in the file of the line must exist. If not, the line does not start
# =====================================================================================================================
def check():
    errors = []
    events = {}                                                      # StateChart -> its events
    for statechart in statecharts.values():
        events[statechart["id"]] = events_of(statechart)
    for message in line["PAYLOAD"]:
        to, event = message["to"], message["event"]["type"]
        if event not in events.get(to, []):
            errors.append("PAYLOAD: there is no %s with the event %s" % (to, event))

    for grafcet in grafcets:
        if grafcet.step is None:
            errors.append("%s: there is no initial step" % grafcet.name)
        for step in grafcet.steps.values():
            for rule in (step.get("action", ""), step.get("part", "")):
                errors += wrong_names(rule, grafcet.names)
        for transition in grafcet.transitions:
            old, new, condition = transition["from"], transition["to"], transition["if"]
            if old not in grafcet.steps or new not in grafcet.steps:
                errors.append("%s: there is no step %s or %s" % (grafcet.name, old, new))
            if "s/X" in condition and condition.split("s/X")[1] != str(old):
                errors.append("%s: %s must end with X%s, the step it starts from" % (grafcet.name, condition, old))
            errors += wrong_names(condition, grafcet.names)

    for block in line["STOP"]:
        for row in rows_of(block):
            errors += wrong_names(block["if"], row) + wrong_names(block["action"], row)

    errors += wrong_amrs()
    if errors:
        sys.exit("The line does not start:\n  " + "\n  ".join(errors))


def wrong_amrs():
    """an AMR must start on its node, already turned; all the AMRs must have the same speed, because the route is one"""
    errors = []
    for amr in types.get("AMR", []):
        node, before = assets[amr.node], assets[path_from(amr.node)[-1]]
        angle = rotation(before, node)
        if amr.position != node["position"] or abs(math.remainder(amr.rotation[1] - angle, 2 * math.pi)) > 0.01:
            errors.append("%s: at node %s position is %s, rotation %.4f" % (amr.id, amr.node, node["position"], angle))
        if (amr.speed, amr.turnSpeed) != (types["AMR"][0].speed, types["AMR"][0].turnSpeed):
            errors.append("%s has not the same speed and turnSpeed as the other AMRs" % amr.id)
    return errors


def wrong_names(rule, names):
    """looks for every "machine.word" of a rule: for sensor.detecting() the scene must have the sensor and its state"""
    errors = []
    for name, type in re.findall(r"for (\w+) in (\w+)", rule):       # for other in AMR: "other" is an AMR
        names = {**names, name: types[type][0]}
    for name, word in re.findall(r"(\w+)\.([a-zA-Z]\w*)", rule):
        machine = names.get(name)
        if not hasattr(machine, word):
            errors.append("there is no %s.%s: %s" % (getattr(machine, "id", name), word, rule))
    return errors


# =====================================================================================================================
# 5. EXCEL FILE - what every machine did and when: one row for every step of the grafcets, with its "name" and "part"
# =====================================================================================================================
def write_activity(grafcet):
    """the grafcet is in a new step: the row of the step before ends now, a new row starts"""
    now = machines["Controller"].seconds()                           # from Play
    step = grafcet.steps[grafcet.step]
    grafcet.row[1] = now
    grafcet.row = [now, None, grafcet.machine, step["name"], eval(step.get("part", "''"), grafcet.names)]
    activities.append(grafcet.row)


def save_excel():
    """the file of the last run, in the folder "excel" of the line: every run writes it again"""
    total = machines["Controller"].seconds()
    excel = Workbook()
    sheet = excel.active
    sheet.title = "Activities"
    sheet.append(["Start [s]", "End [s]", "Duration [s]", "Machine", "Activity", "Part"])
    for start, end, machine, activity, part in activities:
        end = end or total
        if end - start >= 0.1 and "Sensor" not in machine:           # not the steps that end at once, nor the checks
            sheet.append([round(start, 1), round(end, 1), round(end - start, 1), machine, activity, part])
    sheet.auto_filter.ref = sheet.dimensions
    sheet.column_dimensions["E"].width = 40

    sheet = excel.create_sheet("Summary")
    sheet.append([over, "", "%.1f s" % total])
    sheet.append(["Machine", "Moving [s]", "Moving [%]"])
    for machine in machines.values():
        if machine.busy and "." not in machine.id:                   # not the joints of the robots: UR1.link1
            sheet.append([machine.id, round(machine.busy, 1), round(100 * machine.busy / total)])
    folder = os.path.join(line["folder"], "excel")
    os.makedirs(folder, exist_ok=True)
    try:
        excel.save(os.path.join(folder, line["scene"].replace(".json", "_activities.xlsx")))
    except PermissionError:
        print("Excel file not saved: it is open in Excel, close it before the end of the run")


# =====================================================================================================================
# 6. COMMUNICATION - reads the two files, receives the states, sends the events, writes the log
# =====================================================================================================================
client = None                                                        # the connection with the broker
PORTS = {"mqtt": 1883, "mqtts": 8883, "ws": 80, "wss": 443, "http": 80, "https": 443}      # for an address without port


def parts_of(address):
    """the parts of an address of network.json: protocol://host:port/path"""
    url = urlsplit(address)
    if url.scheme not in PORTS or not url.hostname:
        sys.exit("network.json: %s must be protocol://host:port, protocol = %s" % (address, ", ".join(PORTS)))
    return url.scheme, url.hostname, url.port or PORTS[url.scheme], url.path


def connect(address, topic, receive):
    """connects to the broker and subscribes to a topic. The protocol of the address says how:
    mqtt = TCP, mqtts = TCP with TLS, ws = WebSocket, wss = WebSocket with TLS"""
    protocol, host, port, path = parts_of(address)
    new = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, transport="websockets" if protocol in ("ws", "wss") else "tcp")
    if protocol in ("ws", "wss"):
        new.ws_set_options(path=path or "/mqtt")
    if protocol in ("mqtts", "wss"):
        new.tls_set()                                                # the certificate must be trusted by this computer
    new.on_connect = lambda *args: new.subscribe(topic)
    new.on_message = lambda client, userdata, message: receive(message)
    try:
        new.connect(host, port)
    except OSError as error:
        sys.exit("The broker does not answer at %s (%s): check network.json" % (address, error))
    return new


def load(path):
    """reads the file of the line and its scene, creates the machines, the route of the AMRs and the grafcets"""
    line.update(json.load(open(path, encoding="utf-8-sig")))
    scene = os.path.join(os.path.dirname(path), line["scene"])
    for asset in json.load(open(scene, encoding="utf-8-sig"))["assets"]:
        assets[asset["id"]] = asset
        if "statechart" in asset:
            statecharts[asset["id"]] = asset["statechart"]
    for asset in assets.values():
        if "statechart" in asset or "joints" in asset.get("properties", {}):
            machine = create_machine(asset)
            machines[machine.id] = machine
            types.setdefault(machine.type.split("#")[-1], []).append(machine)       # ...factory#Conveyor -> Conveyor
    types["Machine"] = list(machines.values())
    try:
        create_route()
        create_grafcets()
        check()
    except (KeyError, AttributeError) as name:
        sys.exit("The line does not start, not found in the scene: %s" % name)
    line["topic"] = "%s/%s/controller" % (NETWORK["MQTT"]["base_topic"], line["scene"].replace(".json", ""))
    line["folder"] = os.path.dirname(path)
    line["start"] = time.monotonic()
    line["log"] = csv.writer(open(scene.replace(".json", "_log.csv"), "w", buffering=1, newline=""))


def on_message(message):
    """the scene says that a machine has a new state"""
    write_log("state", json.dumps(message))
    for machine in machines.values():
        if machine.receivers[0] == message["id"]:                  # of a robot made of joints, the first joint
            set_state(machine, message["state"])
    run_line()


def run_line():
    """runs the grafcets and sends the events"""
    if machines["Controller"].started() and not over:              # Play pressed in VEB.js
        run_grafcets()
    if messages:
        text = json.dumps(messages if len(messages) > 1 else messages[0])
        client.publish(line["topic"], text)
        write_log("send", text)
        messages.clear()


def write_log(kind, text):
    line["log"].writerow(["%.3f" % (time.monotonic() - line["start"]), kind, text])
    print(kind, text[:170])


def main(path):
    global client
    load(path)
    address = NETWORK["python"]["broker"]
    client = connect(address, line["topic"] + "/sensors", lambda message: on_message(json.loads(message.payload)))
    print("Orchestrator ready on", address, line["topic"], "- press Play in the scene")
    while not over and client.loop(0.01) == 0:                     # receives the messages
        run_line()                                                 # a cycle every 0.01 s
    if not over:
        print("Connection with the broker lost: check network.json and the broker")
    client.disconnect()
    if activities:
        save_excel()


if __name__ == "__main__":
    main(sys.argv[1])
