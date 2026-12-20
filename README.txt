DFE_03 - PHASE 2: line coordinated by an MQTT orchestrator (Digital Factory, Politecnico di Milano)
====================================================================================================

EVERYTHING OF PHASE 2 IS IN THIS FOLDER

Phase2_MQTT\
  README.txt            this file
  serve.py              web server (localhost:8000): gives the scene and the 3D models to VEB.js
  broker\               MQTT broker Mosquitto (1883 for the orchestrator, 9001 wss for VEB.js), certificates
  models\               3D models (.glb) of the scene
  orchestrator\
    orchestrator.py     THE ORCHESTRATOR: decides WHEN every object acts (it does not define positions)
  protocol\veb\         THE MESSAGES, each described by a JSON schema: command, assetState, sensor, conveyor,
                        robot (PP, PP2), robotJoint (joints of UR1)
  line_std\             THE LINE: B1 -> PP -> B2 -> B2E -> PP2 -> B3 -> B3E -> UR1 -> Box
    DFE_03_std.xlsm     THE DIGITAL MODEL (Excel of the course): export buttons -> DFE_03_std.json, _anim.json
    DFE_03_std*.json    scene for VEB.js (made by the Excel)
    test_simulation.py  test without VEB.js

WHO DOES WHAT
  JSON of the scene (Excel)  DEFINES the objects: positions, variables, movements, speeds - in the StateCharts
     conveyors   velocity (variable)                     events start, stop, updateSpeed
     PP, PP2     positions and times of every step        events home, down, grip, toPlace, release, toPick
                 (variables <step><n>_<joint>, _time, _delay)
     UR1         its joints UR1.link1..6, as in Phase 1: the paths to the 10 cells of the box; event go
     sensors     Idle / Detecting (physics)
     No StateChart sends events to another one.
  MQTT (broker)              CARRIES the messages: publish / subscribe, the clients never talk directly
  orchestrator.py            COORDINATES: reads the states of the scene and sends the events, at the right time

  Columns of the Excel read by the orchestrator: type, statechart, successors (flow of the part), assignmentTo
  (sensors: end of a conveyor or place of a robot), properties (Controller: lot; robots: control steps / cycle).

CHANGE THE BEHAVIOUR OF AN OBJECT
  - for good: change the value in the Excel (statechart of the asset), export, run again;
  - from the orchestrator: table PAYLOAD at the top of orchestrator.py, e.g.
        "stB1": {"start": [{"variable": "velocity", "value": [0, 0, -300]}]}
    the event is sent as {"to": "stB1", "event": {"type": "start", "payload": [...]}} and the StateChart writes the
    payload into its variables before acting (as the example safetyCheck2 of the course).
    Note: a step of a robot lasts the time written in its StateChart ("after"): a longer move needs that time too.

MESSAGES (topics of the scene, star architecture of the course)
  VEB.js scene  --{"id": "SensorPick", "state": "Detecting"}-->  /DF/DFE_03_std/controller/sensors  --> orchestrator
  VEB.js scene  <--{"to": "stB1", "event": {"type": "stop", "payload": []}}-- /DF/DFE_03_std/controller <-- orchestrator

RUN (VS Code, folder DFE_local, Run and Debug)
  "Phase 2 std - MQTT line"   broker + web server + orchestrator with line_std\DFE_03_std.json; the scene opens
  then press Play in the Animation panel of VEB.js. If the page stays white: Ctrl+Shift+R.
  Other entries: "Phase 2 std - test without VEB.js (simulation)"; first time only "Install Python packages (once)".

LINK OF THE SCENE (the web server must be running)
  https://digital-factory.io/vebjs/?inputscene=http://localhost:8000/line_std/DFE_03_std&inputanim=http://localhost:8000/line_std/DFE_03_std_anim&inputenv=http://localhost:8000/line_std/DFE_03_std_env&inputconfig=http://localhost:8000/line_std/DFE_03_std_config&repoMod3d=http://localhost:8000/models/

AMR LINE (Phase 2.1, restored as it was before VDA 5050 was removed)
  line_amr\                    scene DFE_03_amr_mqtt (+ _anim, _env, config), DFE_03_amr.xlsm, line.json, amr_config.json,
                               build_line.py, programs\, tools\, test_simulation.py, vda5050_amr.py
  orchestrator\orchestrator_amr.py   orchestrator of the AMR line (fleet control VDA 5050), reads line_amr\line.json
  protocol\vda5050\            VDA 5050 standard and its JSON schemas (MIT license)
  protocol\veb_amr\            schemas of the scene messages of the AMR line (old format: "event": "stop")
  Run: VS Code > Run and Debug > "Phase 2.1 - AMR line", then Play in VEB.js.
       Test without VEB.js: "Phase 2.1 - test without VEB.js (simulation)".
