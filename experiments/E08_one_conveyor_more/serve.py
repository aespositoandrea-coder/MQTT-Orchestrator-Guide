"""
serve.py of the experiment E08 - One conveyor more
changed   scene: conveyor B2M (304 mm) with SensorZ2M between B2 and B2E, 23 assets after it moved by 304 mm; rules: 1
          line in PAYLOAD, 1 new row and 1 changed in LINES
expected  END 10 parts in the box

Press the run button: broker, web server and orchestrator start and the scene opens in the browser. Then press Play in
VEB.js and wait for END or FAULT. In this folder there are only the scene and the rules of the experiment: the
orchestrator, the broker, the addresses and the 3D models are the ones of the main folder.
"""
import os
import sys

sys.dont_write_bytecode = True
FOLDER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(FOLDER))
from run_experiment import start

start(os.path.basename(FOLDER))
