"""
serve.py of the experiment E13 - Anomaly: a part is lost during the transport
changed   scene: load of AMR1 = 1 at the start, but no part is on it
expected  FAULT a part of AMR1 is not in the box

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
