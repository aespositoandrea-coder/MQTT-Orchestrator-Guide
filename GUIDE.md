# Guide

Details for those who want to change a line or make a new one. To start the scenes see the [README](README.md).

**Contents:** [Check the installation](#check-the-installation) · [Results of a run](#results-of-a-run) · [Addresses: what to change and where](#addresses-what-to-change-and-where) · [How the pieces talk](#how-the-pieces-talk) · [The orchestrator](#the-orchestrator) · [Change a line](#change-a-line) · [Add a line](#add-a-line) · [Improvements with respect to the first part](#improvements-with-respect-to-the-first-part)

## Check the installation

With the files as they are downloaded, both lines must end with `END 10 parts in the box`. In VEB.js, with the broker on the same computer, the pick and place line took 80.5 s from Play to END and the line with AMRs 84.6 s (30 December 2026). From the links the times are 5-10 % longer.
The time is in the sheet `Summary` of the Excel file.

| What happens | Why | What to do |
|---|---|---|
| `The broker does not answer at ...` | the port in `network.json` is not the one of `mosquitto.conf`, or Mosquitto is not installed in the default folder | see [Addresses](#addresses-what-to-change-and-where) |
| `... is in use: serve.py is already running` | another program uses port 8000 | close it, or change the port |
| `python` opens the Microsoft Store | Python is not in the path | write `py` instead of `python` |
| the page of VEB.js is white | old files in the browser | `Ctrl+Shift+R` |
| Play is pressed, but the terminal shows no `state` | VEB.js is not connected to the broker | make the certificate again (step 3 in the README), close the browser and start `serve.py` again |
| `FAULT ... does not end its movement` | the page was hidden or paused | keep it visible |

On Linux and macOS install Mosquitto and mkcert with the package manager and write `mkcert` instead of `.\mkcert.exe`: `serve.py` starts Mosquitto directly.

Versions used: Python 3.14, Mosquitto 2.1.4, paho-mqtt 2.2.0, openpyxl 3.1, Windows, Chrome.

## Results of a run

| File, in the folder of the line | What it contains |
|---|---|
| `<scene>_log.csv` | every message sent and received and every change of step, with its time. Written again at every run |
| `excel/<scene>_activities.xlsx` | sheet `Activities`: what every machine did, when and with which part; sheet `Summary`: result and working time of every machine. Written again at every run: it must not be open in Excel. With `CTRL+C` it is not written |
| `logs/<date>_<END or FAULT>/` | log, scene and file of the line of that run: the results with their conditions |

## Addresses: what to change and where

As downloaded, everything is on your computer and **nothing has to be changed**. An address is `protocol://host:port`: the protocol is how to connect, the host is the computer (`127.0.0.1` and `localhost` are "this computer"),
the port is the program on that computer. The addresses are in two files, and the line numbers are the ones shown on the left in VS Code.

**`network.json`**, in the main folder: where the programs look for the broker and for the files.
```
 1  {
 2    "MQTT": {
 3      "broker": "wss://127.0.0.1:9001/mqtt",      <-- broker, used by VEB.js
 4      "base_topic": "/DF",                         <-- first part of the topics
 5      "QoS": 0
 6    },
 7    "python": {
 8      "broker": "mqtt://127.0.0.1:1883",          <-- the same broker, used by the orchestrator
 9      "web": "http://localhost:8000"              <-- scenes and 3D models, used by VEB.js
10    },
```
**`orchestrator\broker\mosquitto.conf`**: where the broker listens.
```
 8  listener 9001 127.0.0.1                          <-- for VEB.js:           as line 3 of network.json
13  listener 1883 127.0.0.1                          <-- for the orchestrator: as line 8 of network.json
```

| I want to change | File | Line | From | To (example) |
|---|---|---|---|---|
| port of the orchestrator | `network.json` | 8 | `mqtt://127.0.0.1:1883` | `mqtt://127.0.0.1:1999` |
| | `mosquitto.conf` | 13 | `listener 1883 127.0.0.1` | `listener 1999 127.0.0.1` |
| port of VEB.js | `network.json` | 3 | `wss://127.0.0.1:9001/mqtt` | `wss://127.0.0.1:9443/mqtt` |
| | `mosquitto.conf` | 8 | `listener 9001 127.0.0.1` | `listener 9443 127.0.0.1` |
| port of the files | `network.json` | 9 | `http://localhost:8000` | `http://localhost:8080` |
| first part of the topics | `network.json` | 4 | `/DF` | `/DF/esposito` |

After a change close the broker, `Stop-Process -Name mosquitto`, and start `serve.py` again. If an address is wrong the orchestrator says which one and closes.

### Your own address (broker reached by other computers)

For example, the computer with the broker has the address `192.168.1.50` (on Windows: `ipconfig`, line "IPv4 Address"). A name can be used in the same way.

| Step | Where | Line | Write |
|---|---|---|---|
| 1 | `network.json`, on every computer | 3 | `"broker": "wss://192.168.1.50:9001/mqtt",` |
| 2 | `network.json`, on every computer | 8 | `"broker": "mqtt://192.168.1.50:1883",` |
| 3 | `mosquitto.conf`, on the computer with the broker | 8 | `listener 9001 0.0.0.0` |
| 4 | `mosquitto.conf`, on the computer with the broker | 13 | `listener 1883 0.0.0.0` |
| 5 | terminal in `orchestrator\broker`, on the computer with the broker | - | `.\mkcert.exe -cert-file certs\localhost.pem -key-file certs\localhost-key.pem localhost 127.0.0.1 192.168.1.50` |

6. Close the broker and start `serve.py` on its computer. If Windows Firewall asks, allow Mosquitto on **private** networks.
7. A browser on another computer must trust the certificate: copy there `rootCA.pem` (its folder is written by `.\mkcert.exe -CAROOT`) and install it in "Trusted Root Certification Authorities". **Never give `rootCA-key.pem` to anyone.**
8. If more people use the same broker, everyone writes a different `base_topic` in line 4 of `network.json`.

Line 9 of `network.json` does not change: every computer gives the files to its own browser, and a browser accepts `http` only from `localhost`. If the files are on a web server with https, write its address, for example
`"web": "https://<user>.github.io/<repository>"`: `serve.py` does not start its own.

`mosquitto.conf` accepts every client (line 16, `allow_anonymous true`), and the programs cannot send a password: use this configuration only in a network that you trust.
`serve.py` starts Mosquitto only if the addresses in lines 3 and 8 are the ones of its own computer.

### Other addresses

| Address | File | Line |
|---|---|---|
| broker of the links | `network_web.json` | 4 |
| VEB.js, for the version on a computer | `serve.py` | 32 |
| VEB.js, for the links | `index.html` | 61 |

To publish your own links: fork this repository, then **Settings > Pages > Deploy from a branch > main**. The links are `https://<user>.github.io/<repository>/?line=line_std`, `?line=line_amr` and `?line=E03` ... `?line=E13`. No file has to be changed.
`network_web.json` and `index.html` are only in the repository, not in the ZIP.

## How the pieces talk

The plant is run by a central orchestrator in a **star architecture**: the machines never trigger each other in
cascade. Every StateChart publishes its state, the orchestrator decides what happens next and sends the events.

```
 scene JSON                                    PAYLOAD&LINES JSON
 machines, StateCharts, data                   values and rules
   |                |                                  |
   |                +---------------------------+      |
   v                                            v      v
 VEB.js  -- states -->  broker  -- states -->  orchestrator
         <-- events --  (MQTT)  <-- events --
```

| Piece | Answers to | What it does |
|---|---|---|
| scene JSON (`DFE_03_std.json`, `DFE_03_amr_mqtt.json`) | **who** is there and **how** it moves | assets, StateCharts (states, events, positions, times), properties. Read by VEB.js and by the orchestrator |
| `PAYLOAD` in the file of the line | **with which values** | the values sent with an event, for example the velocity of `stB1` |
| `LINES` in the file of the line | **when** | the rules, written in GRAFCET: PP starts if there is a part and the place is free |
| orchestrator | - | reads the two files and **decides**: no name of a robot or of a conveyor is written in it |
| MQTT broker | - | **carries** the messages, it does not know what they mean |

One round, with the real messages:

1. VEB.js publishes a state on `/DF/<scene>/controller/sensors`: `{"id": "SensorPick", "state": "Detecting"}`
2. The broker carries it to the orchestrator.
3. In the sequence of PP step 20 is active and its condition becomes true: step 21 starts.
4. The orchestrator publishes an event on `/DF/<scene>/controller`: `{"to": "stPP", "event": {"type": "move", "payload": []}}`
5. The broker carries it to VEB.js; the StateChart of PP makes the movement.
6. VEB.js publishes `{"id": "PP", "state": "moving"}`, and so on.

The machines never talk to each other and no StateChart sends events to another one (the only exception is in the [scenes of the link](README.md#limits-of-the-links)): the rules connect **the state of one
machine** to **the event of another one**.

Where the movements are written: conveyors, velocity; robots, positions and times of every step in their StateChart (UR1 and UR2 have
one movement for each place: the message says which one, `cell`); AMRs, the nodes of the scene: position,
rotation and times are calculated from them and sent with the message.

### The rules are written in GRAFCET (IEC 60848)

GRAFCET is the standard language for the sequences of an automation. A sequence has steps, transitions with a condition, and actions. The one of PP, for example:

```
 [20 waits]      -- part present, place free    --> [21 takes: PP.move()]
 [21 takes]      -- pick sensor free            --> [22 places]
 [22 places]     -- place sensor sees the part  --> [23 goes back]
 [23 goes back]  -- PP stopped                  --> [20 waits]
```

| | StateChart | GRAFCET |
|---|---|---|
| Where | scene JSON | `LINES` |
| Of what | one machine | the line |
| Says | how it moves | when it starts, looking at the other machines |
| Executed by | VEB.js | orchestrator |

GRAFCET does not travel on MQTT: the messages are the ones of the course. In the comments of the code a sequence is called "grafcet".

## The orchestrator

In the scene every machine has a **basic StateChart** and knows how to move: sensor `Idle` / `Detecting`; conveyor
`stopped` -move-> `moving` -stop-> `stopped`; robot `stopped` -move-> `moving` (its whole cycle: pick, place, back)
-> `stopped`; AMR `stopped` -move-> `moving` -> `stopped`, with position, rotation and times in the payload. The orchestrator **connects** the
machines: it receives their states and tells them when to move.

A line is described in **one JSON file**; the orchestrator reads it and executes it:

| In the file of the line | What it is for |
|---|---|
| `scene` | the JSON of the scene, in the same folder |
| `PAYLOAD` | the values sent with the events, written as the messages of the course |
| `LINES` | the rules: sequences, time limits, faults and end of the lot |
| `STOP` | what conveyors, robots and AMRs do at the end of the lot and in case of a fault |

A sequence of `LINES`:
```json
{"name": "conveyor to a robot",
 "for": [{"conveyor": "B1",  "sensor": "SensorPick"},
         {"conveyor": "B2E", "sensor": "SensorStop"}],
 "steps": [
  {"step": 10, "name": "stopped, with a part at the end", "initial": true},
  {"step": 11, "name": "moves", "action": "conveyor.move()"},
  {"step": 12, "name": "stops", "action": "conveyor.stop()"}],
 "transitions": [
  {"from": 10, "to": 11, "if": "conveyor.stopped() and not sensor.detecting()"},
  {"from": 11, "to": 12, "if": "conveyor.moving() and sensor.detecting()"},
  {"from": 12, "to": 10, "if": "conveyor.stopped()"}]}
```

| Word | Meaning |
|---|---|
| `for` | one sequence for every row, or for every machine of a type (`"for": {"amr": "AMR"}`) |
| `initial` | the step that is active at the start |
| `name`, `part` | the text and the number of the part in the Excel file of the run (`"part": "robot.parts"`) |
| `action` | done once, when the step starts; more actions are divided by `;` |
| `from`, `to`, `if` | when step `from` is active and the condition is true, step `from` ends and step `to` starts |
| `20s/X21` | true when the sequence has been in step 21 for 20 seconds (writing of the standard); it is written alone, in a transition that starts from step 21 |

How it works: a sequence is in one step at a time. The orchestrator works in cycles, as a PLC (one every 0.01 s and one at every message of
the scene): first it looks at all the conditions, then all the sequences with a true condition go to their next step and do its action. The
order in which the sequences are written does not matter. If two transitions from the same step are true together, the first one that is written is
taken: it is better to write conditions that exclude each other.

The standard defines the drawing and the rules, not a file format: the words of this JSON are ours, conditions and actions are written in
Python. Not available: one transition with more steps before or after it (parallel movements are separate sequences), step variables
`X21` alone, macro-steps, continuous actions.

**There are no classes**, neither to write nor in `orchestrator.py`. In `if` and `action` a machine has what the JSON of the scene says of it:

| In the scene | In a rule |
|---|---|
| event `move` of the StateChart of `PP` | `PP.move()` sends it |
| state `Detecting` of the StateChart of `SensorPick` | `SensorPick.detecting()` asks if it is in that state |
| property `parts` of `PP` | `PP.parts`: the scene gives the start value, the actions change it |
| type `AMR` of the asset | `AMR` is the list of the machines of that type |

What can be written in `if` and `action`:

| Writing | Meaning | Example |
|---|---|---|
| `machine.state()` | the machine is in that state | `robot.stopped()` |
| `not`, `and`, `or` | logical operators | `pick.detecting() and not place.detecting()` |
| `==`, `!=`, `<`, `>`, `<=`, `>=`, `in` | comparison of values | `robot.parts < Controller.lot` |
| `all(... for x in TYPE)` | true for all the machines of a type | `all(other.node != 'L' for other in AMR)` |
| `machine.state` | complete name of the state, as a text | `'back' in UR1.state` |
| `TYPE[n]` | machine number n of a type, starting from 0 | `SensorVolume[UR2.parts - 1].detecting()` |
| `machine.event()` | sends an event, with the values of `PAYLOAD` | `conveyor.move()` |
| `machine.event([...])` | sends an event with the values given by the rule | `UR1.move([{'variable': 'cell', 'value': 3}])` |
| `=`, `+=`, `-=` | changes a property | `amr.load += 1` |
| `;` | separates more actions, done in order | `robot.move(); robot.parts += 1` |
| `stop_line(reason, text)` | stops the line, with reason `END` or `FAULT` | `stop_line('FAULT', robot.id + ' does not end its movement')` |

The properties used as counters are `lot` (Controller: parts to bring into the box), `parts` and `placed` (robots: cycles started, parts seen in the box), `node`, `load` and
`capacity` (AMRs: where it is, parts on board, their maximum number). A new property needs no declaration: write it in the scene and use it in a rule.

A new type of machine (for example a press with the events `close` and
`release`) needs only its asset in the scene and its sequence.

**In the two scenes look for `ORCHESTRATOR`** (Ctrl+F): it is in the `properties` of every asset that the orchestrator uses, and says
which events, states and data it takes from there. The data are in the lines just below it.

**Path of the AMRs.** The nodes are assets of the scene without a 3D model; the speeds are in the properties of the AMRs:
```json
{"id": "N1", "type": "https://w3id.org/ontoeng/factory#BufferRestingPosition", "position": [1000, 0, -1548.5],
 "placementRelTo": "building", "successors": ["N2"]}
```
```json
"properties": {"node": "Q1", "speed": 800, "turnSpeed": 2.6}
```
When it loads the scene, the orchestrator follows `successors` from the node of each AMR and makes `Controller.route`, used in the rules: for
every node the next one (`next`), the angle (`turn`) and the values of the event `move` (`payload`): `turnTime` = angle / `turnSpeed`,
`moveTime` = distance / `speed`. To move, add or remove a node, or to change the speed, change only the scene.

- The path is a loop: every node has one node before it and one after it.
- An AMR starts on its `node`, already turned: if not, the line does not start and the message says the right position and rotation.
- All the AMRs have the same speed, because the route is one.
- UR1 works at the node `L` and UR2 at the node `U`: if one of them moves, the movements of the robot and the sensor must move too.

**Check at the start.** Before Play the orchestrator looks in the scene for the machines, types, StateCharts, events, states and
properties named in the file of the line, the steps named in the transitions, the nodes in `successors` and the start node of every AMR. If one does not exist the line does not start and its scene does not open:
```
The line does not start:
  there is no SensorPick.detected: conveyor.moving() and sensor.detected()
```

**Time limits and faults.** They are transitions of the sequences that lead to a step `fault`.

| What happens | Limit | Result |
|---|---|---|
| a machine does not answer to an event (sequence `answer`) | 3 s | `FAULT B2 does not answer: sent move` |
| a robot or an AMR does not end its movement (`20s/X21`) | 20 s for each step | `FAULT PP does not end its movement` |
| a robot does not take or place the part | end of the cycle | `FAULT PP did not take the part at SensorPick` |
| a part does not arrive in the box (seen by the sensor of its cell, `SensorCell1` ... `SensorCell10`) | end of the cycle of the robot | `FAULT a part of AMR1 is not in the box` |
| an AMR is at the node `L` but `SensorL` does not see it | 3 s | `FAULT SensorL does not see AMR1` |
| no part arrives at the first robot, but the lot is not over (sequence `part at the first robot`) | 10 s | `FAULT no part arrives at SensorPick` |
| a part moved by a robot does not arrive at the next one (sequence `part between two robots`) | 30 s | `FAULT no part arrives at SensorStop` |

The last two find a part that fell or is blocked on a conveyor. If only one part falls and the others go on, the fault comes when the next robot has
taken all the others. The limits are longer than the longest wait measured in VEB.js (1 s and 16 s): with longer or slower conveyors they must be changed.
To try it in VEB.js: write `"lot": 11` in the Controller of the scene, where the parts are 10.

**A robot says when it has released the part.** In the line with AMRs the cycle of UR1 and UR2 has two states, with the same movements as before: `moving_2` (takes the part, places it, opens the fingers) and
`moving_back_2` (goes back, without a part). When the scene publishes `{"id": "UR1", "state": "moving_back_2"}` the orchestrator sends the AMR away at once, and does not wait until the robot is back:
```
{"from": 52, "to": 50, "if": "'back' in UR1.state or UR1.stopped()"}
```
In the rules the state is read up to the first `_`, so `UR1.moving()` is true in both states; `UR1.state` is the complete name. With this change the lot takes 84.6 s instead of 95.4 s (VEB.js, broker on the same computer).

**Count of the parts.** `END` comes when `Controller.lot` parts have been **seen in the box**, not when the robot has done `lot` cycles: `parts` = cycles started,
`placed` = parts seen by the ten presence sensors of the box, one in the support of each cell (`SensorCell1` ... `SensorCell10`, type `SensorVolume`). In the rules `SensorVolume` is the list of
the ten sensors, in the order of the cells: `SensorVolume[UR2.parts - 1].detecting()` = there is a part in the cell that UR2 is filling. VEB.js does not see a part held by a gripper: the sensor sees it when the
fingers release it.
To try it in VEB.js: write `"load": 1` in `AMR1` of the scene: the orchestrator believes that there is a part that is not there.

Then the orchestrator does what is written in `STOP` and ends:

| Type | At a fault | Event |
|---|---|---|
| conveyors | stop at once | `stop` |
| robots | end the step that they are doing and stay there (state `blocked`), a part in the gripper is not released | `stop` |
| AMRs | if they are already travelling they reach the next node, then they stay there (state `blocked`) | `stop` |

To let a robot end its whole cycle, remove its block from `STOP`. To start again: close `serve.py`, start it, press Play.
**Keep the two pages of VEB.js visible during the run:** a hidden or paused page does not move, and after the limit it is a FAULT.

| Section of orchestrator.py | What it is for |
|---|---|
| 1. MACHINES | makes a machine from every asset of the scene: events and states from the StateChart, data from the properties |
| 2. ROUTE OF THE AMRs | calculates the route from the nodes of the scene; a line without AMRs has no route |
| 3. GRAFCETS | executes the sequences of the file of the line, and `STOP` |
| 4. CHECK | before Play: machines, events, states, properties and steps named in the file of the line must exist |
| 5. EXCEL FILE | writes what every machine did and when, in the folder `excel` of the line |
| 6. COMMUNICATION | reads the two files and the addresses, receives the states, sends the events, writes the log |

Positions and times of the robots are in their StateChart.

## Change a line

`orchestrator.py` does not change. After every change the check at the start says what is missing or misspelled.

| To change | Where |
|---|---|
| the lot | `lot` of the `Controller`, in the scene: at most 10, the cells of the box |
| the speed of a conveyor | its row in `PAYLOAD`, in the file of the line |
| the speed of the AMRs | `speed` and `turnSpeed` in their `properties`, in the scene |
| the movements of a robot | positions and times in its StateChart, in the scene |

**Add a conveyor.** In the scene copy a conveyor with its sensor, change the names, add them also to the list `scene` at the beginning of the file and move the assets that come after it. In the
file of the line add its speed to `PAYLOAD`, one row in the `for` of its sequence (`conveyor to a robot` or `conveyor to a conveyor`), and correct the row of the conveyor before it.

**Add an AMR.** In the scene copy an AMR with its parts (chassis, clamps, jaws), change the name everywhere and add them to the list `scene`. In `node` write a free node, and in `position` and `rotation` the values of
that node: if they are wrong, the check gives the right ones. The rules do not change, because the sequence is written for all the machines of type `AMR`.

**Change the route.** Move a node: change its `position`. Add a node: write the new asset, add it to the list `scene` and write its name in `successors` of the node before it. Exclude a node: in `successors` of the node before it
write the name of the node after it. Angles and times are calculated at the next start.

## Add a line

`orchestrator.py` does not change. A new line needs:

1. a new folder next to `line_std`, with the scene of VEB.js (`<scene>.json`, `<scene>_anim.json`, `<scene>_env.json`). Every machine has its own StateChart, with no events for the others;
2. the file of the line in the same folder, for example a copy of `PAYLOAD&LINES_pick_and_place.json` with the name of the scene and the new rules;
3. one row in `serve.py`, lines 28-31: `"line_new": ("PAYLOAD&LINES_new", "<scene>"),`.

Then `python serve.py line_new`. The check at the start says what is missing or misspelled.

## Improvements with respect to the first part

The first part is the pick and place line of [DFE-project-work](https://github.com/aespositoandrea-coder/DFE-project-work). It brought the ten parts into the box, but its control was difficult to change:

- 15 machines had 19 direct links: every StateChart contained the names of other machines;
- the sensors took decisions: they stopped conveyors, started robots and counted the parts;
- the lot of ten parts was written as states repeated ten times, in four StateCharts;
- an event could be lost if the robot was not ready, and a part not taken gave no message.

Now a StateChart describes what a machine **can do**, and the rules of the orchestrator decide **when**.

**3D models and layout**

| Asset | Line | Change | Reason |
|---|---|---|---|
| Conveyors, robots, sensors, parts, box, grid | pick and place | none: same models, same positions | they worked, and the two versions can be compared |
| Controller | both | new `ControlCabinet.glb` | it receives Play and holds the lot |
| Box | both | ten supports `BoxSupports.glb`, ten sensors `PresenceSensor.glb` | to count the parts that are really in the box |
| B2, B2E, B3, B3E, PP, PP2 and their sensors | AMR | removed | the AMRs transport the parts |
| UR1 | AMR | moved to the end of the conveyor, on a second pedestal | it loads the AMRs |
| UR2 | AMR | new, same model as UR1, in the place UR1 had | the descents into the ten cells were already verified |
| AMR1, AMR2, AMR3 | AMR | new `AMR_MiR250_s50.glb`: a MiR250 in scale 1:2 with two clamps | a real vehicle as reference; the clamps hold the parts during the travel |
| SensorL, SensorU | AMR | new, on the stands `SensorStand.glb`, `SensorStandReceiver.glb` | they confirm that the AMR is in front of the robot |
| Nodes of the route | AMR | twelve new assets without a 3D model: only the orchestrator uses them | the route is part of the digital model |

**StateCharts of the pick and place line**

| Machine | First part | Now | Reason |
|---|---|---|---|
| Controller | not present: Play started B1 | `idle`, `started` | Play starts the orchestrator, which starts the machines |
| B1 | 3 states | `stopped`, `moving`; the speed is a variable | one StateChart for all the conveyors |
| B2, B3 | 4 states | as B1 | the states `wait` and `off` contained decisions about the line |
| B2E, B3E | 6 states; they stopped and restarted B2 and B3 | as B1 | a conveyor must not command another conveyor |
| Sensors | from 2 to 42 states; they counted and commanded | `Idle`, `Detecting` | a sensor only says if a part is there |
| PP, PP2 | `init`, `rest`, `pick`, `place`, `back` | `homing`, `stopped`, `moving`, `blocked` | one event starts the whole cycle; the robot can be stopped after a fault |
| UR1 | 41 states | no StateChart: its joints receive the event | no intermediate step between orchestrator and joints |
| Joints of UR1 (six) | 161 states each, the ten paths in a fixed order | `stopped`, `moving_1` ... `moving_10`, `blocked` | the message chooses the cell; the positions are the same |

**Result**

| | First part | Now |
|---|---|---|
| Place of the logic | 21 StateCharts | one line file |
| States in the StateCharts | 1146 | 126 |
| Links between machines | 19, and 7 inside UR1 | 0 |
| To change the lot | rewrite four StateCharts | change one number |
| Cycle of PP | 5.2 s | 4.7 s |

The only links between machines that remain are the interlocks of the scenes opened from the links (see [Limits of the links](README.md#limits-of-the-links)).
