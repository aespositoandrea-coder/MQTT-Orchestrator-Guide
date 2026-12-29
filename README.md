# MQTT orchestrator for production lines

This repository is the continuation of [DFE-project-work](https://github.com/aespositoandrea-coder/DFE-project-work), which contains the first part of
the project: the pick and place line in VEB.js, where the machines send events to one another. Here the same line, and a second one with mobile robots
(AMRs), are controlled by one external program that exchanges MQTT messages with VEB.js.

Digital Factory, Prof. M. Urgo and W. Terkaj, Politecnico di Milano, A.Y. 2026/27. Author: Andrea Esposito.

## Open the scenes in VEB.js

| Line | Scene |
|---|---|
| Pick and place line | **[Open in VEB.js](https://digital-factory.io/vebjs/?inputscene=https://raw.githubusercontent.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/main/line_std/DFE_03_std&inputanim=https://raw.githubusercontent.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/main/line_std/DFE_03_std_anim&inputenv=https://raw.githubusercontent.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/main/line_std/DFE_03_std_env&repoMod3d=https://raw.githubusercontent.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/main/orchestrator/models/)** |
| Line with AMRs | **[Open in VEB.js](https://digital-factory.io/vebjs/?inputscene=https://raw.githubusercontent.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/main/line_amr/DFE_03_amr_mqtt&inputanim=https://raw.githubusercontent.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/main/line_amr/DFE_03_amr_mqtt_anim&inputenv=https://raw.githubusercontent.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/main/line_amr/DFE_03_amr_mqtt_env&repoMod3d=https://raw.githubusercontent.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/main/orchestrator/models/)** |

The scenes and the 3D models are read from this repository. These links are for looking at the lines: the machines move only when the orchestrator sends them
the messages, so to see a line at work follow the next section.

## Run the lines on GitHub

Nothing to install: broker, orchestrator and files run in a GitHub Codespace, a computer of GitHub that opens in the browser. A GitHub account is needed.

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/aespositoandrea-coder/MQTT-Orchestrator-Guide)

1. Press the button, then **Create codespace**. The first time it takes a few minutes.
2. `serve.py` starts by itself in the terminal. If it asks for it, open the tab **PORTS**, right click on 8000 and on 9001 and choose **Port Visibility > Public**.
3. In the terminal, `Ctrl`+click on the link after `scene:` of one line. Wait for the scene and press **Play** within two minutes. Keep the page visible.
4. The terminal shows every MQTT message and, at the end, END or FAULT.
5. To run again: `CTRL+C`, then `python serve.py`, and open the new scene. At the end stop the codespace from [github.com/codespaces](https://github.com/codespaces).

To run the lines on your own computer see [Setup](#setup-once-windows) and [Run](#run).

## The orchestrator

The plant is run by a central orchestrator in a **star architecture**: the machines never trigger each other in
cascade. Every StateChart publishes its state, the orchestrator decides what happens next and sends the events.

## How the pieces talk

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
| `LINES` in the file of the line | **when** | the rules, written as grafcets: PP starts if there is a part and the place is free |
| orchestrator | - | reads the two files and **decides**: no name of a robot or of a conveyor is written in it |
| MQTT broker | - | **carries** the messages, it does not know what they mean |

One round, with the real messages:

1. VEB.js publishes a state on `/DF/<scene>/controller/sensors`: `{"id": "SensorPick", "state": "Detecting"}`
2. The broker carries it to the orchestrator.
3. In the grafcet of PP step 20 is active and its condition becomes true: step 21 starts.
4. The orchestrator publishes an event on `/DF/<scene>/controller`: `{"to": "stPP", "event": {"type": "move", "payload": []}}`
5. The broker carries it to VEB.js; the StateChart of PP makes the movement.
6. VEB.js publishes `{"id": "PP", "state": "moving"}`, and so on.

The machines never talk to each other and no StateChart sends events to another one: the rules connect **the state of one
machine** to **the event of another one**.

Where the movements are written: conveyors, velocity; robots, positions and times of every step in their StateChart (UR1 and UR2 have
one movement for each place: the message says which one, `cell`); AMRs, the nodes of the scene: position,
rotation and times are calculated from them and sent with the message.

### The rules are grafcets (IEC 60848)

A grafcet has steps, transitions with a condition, and actions. PP, for example:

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

GRAFCET does not travel on MQTT: the messages are the ones of the course.

## Files

```
  README.md             this file
  .devcontainer\        what a GitHub Codespace installs and starts
  network.json          ADDRESSES: protocol, host and port of the broker and of the web server
  serve.py              STARTS EVERYTHING: broker, web server, orchestrators, scenes
  orchestrator\
    orchestrator.py     THE ORCHESTRATOR, the same for every line: machines from the scene, grafcets, MQTT, log, Excel
    broker\             configuration of the MQTT broker Mosquitto (1883 for the orchestrator, 9001 wss for VEB.js), certificates; mosquitto_codespace.conf for GitHub
    models\             3D models (.glb) of the scenes
  line_std\             line of the first part, with MQTT: B1 -> PP -> B2 -> B2E -> PP2 -> B3 -> B3E -> UR1 -> Box
    PAYLOAD&LINES_pick_and_place.json  THE FILE OF THE LINE
    DFE_03_std*.json    scene for VEB.js
  line_amr\             AMR line: B1_AMR -> UR1 loads the AMR at L -> AMR1..3 on a loop -> UR2 unloads at U -> Box
    PAYLOAD&LINES_amr.json  THE FILE OF THE LINE
    DFE_03_amr_mqtt*.json  scene for VEB.js
```

## How the orchestrator works (orchestrator.py)

In the scene every machine has a **basic StateChart** and knows how to move: sensor `Idle` / `Detecting`; conveyor
`stopped` -move-> `moving` -stop-> `stopped`; robot `stopped` -move-> `moving` (its whole cycle: pick, place, back)
-> `stopped`; AMR `stopped` -move-> `moving` -> `stopped`, with position, rotation and times in the payload. The orchestrator **connects** the
machines: it receives their states and tells them when to move.

A line is described in **one JSON file**; the orchestrator reads it and executes it:

| In the file of the line | What it is for |
|---|---|
| `scene` | the JSON of the scene, in the same folder |
| `PAYLOAD` | the values sent with the events, written as the messages of the course |
| `LINES` | the grafcets: rules, time limits, faults and end of the lot |
| `STOP` | what conveyors, robots and AMRs do at the end of the lot and in case of a fault |

A grafcet of `LINES`:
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
| `for` | one grafcet for every row, or for every machine of a type (`"for": {"amr": "AMR"}`) |
| `initial` | the step that is active at the start |
| `name`, `part` | the text and the number of the part in the Excel file of the run (`"part": "robot.parts"`) |
| `action` | done once, when the step starts; more actions are divided by `;` |
| `from`, `to`, `if` | when step `from` is active and the condition is true, step `from` ends and step `to` starts |
| `20s/X21` | true when the grafcet has been in step 21 for 20 seconds (writing of the standard); it is written alone, in a transition that starts from step 21 |

How it works: a grafcet is in one step at a time. The orchestrator works in cycles, as a PLC (one every 0.01 s and one at every message of
the scene): first it looks at all the conditions, then all the grafcets with a true condition go to their next step and do its action. The
order in which the grafcets are written does not matter. If two transitions from the same step are true together, the first one that is written is
taken: it is better to write conditions that exclude each other.

The standard defines the drawing and the rules, not a file format: the words of this JSON are ours, conditions and actions are written in
Python. Not available: one transition with more steps before or after it (parallel sequences are separate grafcets), step variables
`X21` alone, macro-steps, continuous actions.

**There are no classes**, neither to write nor in `orchestrator.py`. In `if` and `action` a machine has what the JSON of the scene says of it:

| In the scene | In a grafcet |
|---|---|
| event `move` of the StateChart of `PP` | `PP.move()` sends it |
| state `Detecting` of the StateChart of `SensorPick` | `SensorPick.detecting()` asks if it is in that state |
| property `parts` of `PP` | `PP.parts`: the scene gives the start value, the actions change it |
| type `AMR` of the asset | `AMR` is the list of the machines of that type |

A new type of machine (for example a press with the events `close` and
`release`) needs only its asset in the scene and its grafcet.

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

**Time limits and faults.** They are transitions of the grafcets that lead to a step `fault`.

| What happens | Limit | Result |
|---|---|---|
| a machine does not answer to an event (grafcet `answer`) | 3 s | `FAULT B2 does not answer: sent move` |
| a robot or an AMR does not end its movement (`20s/X21`) | 20 s for each step | `FAULT PP does not end its movement` |
| a robot does not take or place the part | end of the cycle | `FAULT PP did not take the part at SensorPick` |
| a part does not arrive in the box (seen by `SensorBox1`, `SensorBox2`) | end of the cycle of the robot | `FAULT a part of AMR1 is not in the box` |
| an AMR is at the node `L` but `SensorL` does not see it | 3 s | `FAULT SensorL does not see AMR1` |
| no part arrives at the first robot, but the lot is not over (grafcet `part at the first robot`) | 10 s | `FAULT no part arrives at SensorPick` |
| a part moved by a robot does not arrive at the next one (grafcet `part between two robots`) | 30 s | `FAULT no part arrives at SensorStop` |

The last two find a part that fell or is blocked on a conveyor. If only one part falls and the others go on, the fault comes when the next robot has
taken all the others. The limits are longer than the longest wait measured in VEB.js (1 s and 16 s): with longer or slower conveyors they must be changed.
To try it in VEB.js: write `"lot": 11` in the Controller of the scene, where the parts are 10.

**Count of the parts.** `END` comes when `Controller.lot` parts have been **seen in the box**, not when the robot has done `lot` cycles: `parts` = cycles started,
`placed` = parts seen by the two barriers of the box (`SensorBox1` cells 1-5, `SensorBox2` cells 6-10). In VEB.js a barrier does not see a part held by a
gripper, but it sees the fingers: for this reason the beams are in the middle of the cells, between the two fingers, and see a part only when it is released.
`Detecting` goes back to `Idle` after 0.5 s, because the part stays in the beam.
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
| 3. GRAFCETS | executes the grafcets of the file of the line, and `STOP` |
| 4. CHECK | before Play: machines, events, states, properties and steps named in the file of the line must exist |
| 5. EXCEL FILE | writes what every machine did and when, in the folder `excel` of the line |
| 6. COMMUNICATION | reads the two files and the addresses, receives the states, sends the events, writes the log |

Positions and times of the robots are in their StateChart.

## Setup (once, Windows)

Only to run the lines on your own computer. In a GitHub Codespace this is not needed.

Download the repository from GitHub (**Code > Download ZIP**, then extract it) or clone it.

1. Install [Visual Studio Code](https://code.visualstudio.com/) with the **Python** extension,
   [Python 3](https://www.python.org/downloads/) and [Eclipse Mosquitto](https://mosquitto.org/download/) in the default
   folder `C:\Program Files\mosquitto`.
2. Download [mkcert](https://github.com/FiloSottile/mkcert/releases) for Windows, rename it `mkcert.exe` and put it in
   `orchestrator\broker\`.
3. Open this folder in VS Code, then a terminal (**Terminal > New Terminal**), and install the Python packages:
   ```
   pip install -r requirements.txt
   ```
4. In the same terminal make the certificate for `localhost` (it goes in `orchestrator\broker\certs\`):
   ```
   cd orchestrator\broker
   .\mkcert.exe -install
   .\mkcert.exe -cert-file certs\localhost.pem -key-file certs\localhost-key.pem localhost 127.0.0.1
   cd ..\..
   ```
   VEB.js is an https page and connects only to a secure (wss) broker. The certificates are personal: **never upload them**.

On Linux and macOS install Mosquitto and mkcert with the package manager and use `mkcert` instead of `.\mkcert.exe`: `serve.py` starts Mosquitto directly.

## Addresses: protocol, host and port (`network.json`)

No address is written in the Python programs. They are all in `network.json`, read by VEB.js, `orchestrator.py`, `serve.py` and `run_experiment.py`:
```json
"MQTT":   {"broker": "wss://127.0.0.1:9001/mqtt", "base_topic": "/DF", "QoS": 0},
"python": {"broker": "mqtt://127.0.0.1:1883", "web": "http://localhost:8000"}
```

| Entry | What it is |
|---|---|
| `MQTT`, `broker` | the broker for VEB.js, always `wss://` because the page of VEB.js is https |
| `MQTT`, `base_topic` | the first part of the topics. With more people on the same broker everyone writes a different one, for example `/DF/esposito` |
| `python`, `broker` | the same broker for the Python programs |
| `python`, `web` | from where VEB.js takes scenes and 3D models |

An address is `protocol://host:port`. Protocols for the broker: `mqtt` (TCP), `mqtts` (TCP with TLS), `ws` (WebSocket), `wss` (WebSocket with TLS).

| To change | What to write |
|---|---|
| port 1883 of the local broker | the new port in `python`, `broker` and in the second `listener` of `orchestrator\broker\mosquitto.conf` |
| port 9001 of the local broker | the new port in `MQTT`, `broker` and in the first `listener` of `mosquitto.conf` |
| port 8000 of the web server | the new port in `python`, `web` |
| broker on another computer | its name in the two `broker`; `serve.py` does not start Mosquitto. The certificate must be made for that name |
| files taken from GitHub Pages | `"web": "https://<user>.github.io/<repository>"`; `serve.py` does not start the web server |

Before starting with new ports close the broker that is running: `Stop-Process -Name mosquitto`. If an address is wrong the orchestrator says which one and closes.

## Addresses in a GitHub Codespace

GitHub gives every port of a codespace a public address, `https://<name of the codespace>-<port>.app.github.dev`. `serve.py` finds out that it is in a codespace and
gives VEB.js these addresses in place of the ones of `network.json`: `https://...-8000...` for the files and `wss://...-9001...` for the broker. No file has to be changed and no
certificate is needed, because GitHub encrypts the connection. The orchestrator is in the codespace with the broker, so it uses `mqtt://127.0.0.1:1883`, where
`127.0.0.1` is the codespace itself. The messages of VEB.js travel on the internet: every reaction of the line has the delay of the network.

**Do not upload** the certificates (`orchestrator/broker/certs/*.pem`), `mkcert.exe` and the folders `logs` and `excel`. `.gitignore` excludes them when
git is used; the page "Upload files" of GitHub does not read `.gitignore`, so they must be left out by hand.

## Run

- Open `serve.py` and press the run button (or `python serve.py`): broker, web server and orchestrators start, both
  scenes open. Then press **Play** in the Animation panel of VEB.js (white page: `Ctrl+Shift+R`).
- Only one line: `python serve.py line_std` or `python serve.py line_amr`. `CTRL+C` stops everything but the broker, which stays on; to stop
  it: `Stop-Process -Name mosquitto`.
- The terminal of `serve.py` shows every message that passes through the MQTT broker: `state`, from the scene to the
  orchestrator, and `EVENT`, from the orchestrator to the scene:
  ```
  [line_std] state  {"id":"SensorPick","state":"Detecting"}
  [line_std] EVENT  {"to": "stB1", "event": {"type": "stop", "payload": []}}
  ```
- At the end of every run `serve.py` saves the log, the scene and the file of the line in the folder of the line, `logs/<date>_<END or FAULT>`: the results with the
  conditions of the run.
- At the end of every run the orchestrator writes `excel/<scene>_activities.xlsx` in the folder of the line (every run writes it again; it must not be open in Excel): sheet `Activities` (when every machine did what, for how
  long and with which part: the steps of the grafcets with their `name` and `part`), sheet `Summary` (result, how long every machine has moved). With CTRL+C it is not written.
- Every run writes `<scene>_log.csv` next to the scene: every message sent and received and every change of step, with its time.
