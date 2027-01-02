"""
serve.py of the experiment E06 - One AMR more
changed   scene: new asset AMR4 (copy of AMR3) at the node N7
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
