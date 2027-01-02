"""
serve.py of the experiment E04 - Different route: one node added
changed   scene: new node N8 (1900, -1548.5) between N1 and N2; successors of N1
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
