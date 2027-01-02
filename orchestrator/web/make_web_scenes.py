"""
make_web_scenes.py - writes the folder scenes, used by the page of the links (index.html). Run it again after a change of a scene.

The messages of the page cross the internet: if one is late, the part goes past the robot before the conveyor stops. So in these scenes
the sensor in front of a robot also stops its conveyor by itself (event "hold"), as an interlock in a plant. All the rest is the same:
the orchestrator decides when conveyors and robots move, and it also sends the stop.

Usage: python make_web_scenes.py
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "..")
for path in sorted(glob.glob(os.path.join(MAIN, "line_*", "PAYLOAD&LINES_*.json")) + glob.glob(os.path.join(MAIN, "experiments", "E*", "PAYLOAD&LINES_*.json"))):
    line = json.load(open(path, encoding="utf-8-sig"))
    file = os.path.join(os.path.dirname(path), line["scene"])
    scene = json.load(open(file, encoding="utf-8-sig"))
    statecharts = {asset["id"]: asset["statechart"] for asset in scene["assets"] if "statechart" in asset}
    for grafcet in line["LINES"]:
        if grafcet["name"] == "conveyor to a robot":
            for row in grafcet["for"]:
                conveyor, sensor = statecharts[row["conveyor"]], statecharts[row["sensor"]]
                sensor["states"]["Detecting"]["entry"] = {"action": "sendEvent", "event": "hold", "to": conveyor["id"]}
                conveyor["states"]["moving"]["on"]["hold"] = {"target": "stopped"}
                print("%s: %s holds %s" % (os.path.relpath(file, MAIN), row["sensor"], row["conveyor"]))
    name = os.path.basename(os.path.dirname(path))                        # line_std, or E03 of E03_route_nodes_moved
    with open(os.path.join(HERE, "scenes", (name if name.startswith("line") else name[:3]) + ".json"), "w", encoding="utf-8") as web:
        json.dump(scene, web, separators=(",", ":"))
