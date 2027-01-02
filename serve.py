"""
serve.py - starts everything: MQTT broker, web server for VEB.js, one orchestrator for each line, scenes in the browser.
The addresses (protocol, host and port) are in network.json. What is not on this computer is not started, only used.

This file starts the two lines together. To start one scene alone, open the serve.py in its folder.
The terminal shows every message that passes through the MQTT broker:
  state   from the scene to the orchestrator
  EVENT   from the orchestrator to the scene
CTRL+C stops the server and the orchestrators. The same messages are in the log next to the scene of the line.
"""
import http.server
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser

sys.dont_write_bytecode = True                          # no folders __pycache__
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "orchestrator"))
from orchestrator import NETWORK, connect, parts_of

WEB = NETWORK["python"]["web"]                          # where VEB.js finds the files: this computer, or GitHub Pages
BROKER = NETWORK["python"]["broker"]                    # address of the broker for Python
LINES = {                                               # folder -> file of the line, scene
    "line_std": ("PAYLOAD&LINES_pick_and_place", "DFE_03_std"),
    "line_amr": ("PAYLOAD&LINES_amr", "DFE_03_amr_mqtt"),
}
VEBJS = ("https://digital-factory.io/vebjs/?inputscene={web}/{folder}/{scene}&inputanim={web}/{folder}/{scene}_anim"
         "&inputenv={web}/{folder}/{scene}_env&inputconfig={web}/network&repoMod3d={web}/models/")


class Handler(http.server.SimpleHTTPRequestHandler):
    """gives the files of this folder to VEB.js, without cache"""
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def log_request(self, code="-", size="-"):          # only the files that are missing
        if int(code) >= 400:
            super().log_request(code, size)


def is_here(address):
    """is it the address of this computer? localhost, 127.0.0.1, its name or its IP address: only here a program can use it"""
    try:
        with socket.socket() as test:
            test.bind((parts_of(address)[1], 0))
        return True
    except OSError:
        return False


def answers(address):
    """is there a program that listens at this address?"""
    try:
        socket.create_connection(parts_of(address)[1:3], timeout=2).close()
        return True
    except OSError:
        return False


def start_broker():
    """starts Mosquitto, if the broker must be on this computer and is not running"""
    brokers = [address for address in (BROKER, NETWORK["MQTT"]["broker"]) if is_here(address)]
    if all(answers(address) for address in brokers):
        return
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orchestrator", "broker")
    if os.name == "nt":
        subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        os.path.join(folder, "start_broker.ps1")], check=True)
    else:                                               # Linux, macOS
        subprocess.Popen(["mosquitto", "-c", "mosquitto.conf"], cwd=folder, start_new_session=True)
        time.sleep(2)
    for address in brokers:
        if not answers(address):
            sys.exit("The broker does not answer at %s: compare network.json with mosquitto.conf" % address)


def start_web_server(handler):
    """gives the files to VEB.js, if they must come from this computer"""
    if not is_here(WEB):
        print("Files from %s" % WEB, flush=True)
    elif answers(WEB):
        sys.exit("%s is in use: serve.py is already running. Close it (CTRL+C in its terminal) and try again." % WEB)
    else:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", parts_of(WEB)[2]), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        print("Web server on %s - CTRL+C to stop everything" % WEB, flush=True)


def show_messages():
    """a client of the broker, like the scene and the orchestrator: it receives every message and prints it"""
    folders = {scene: folder for folder, (line, scene) in LINES.items()}

    def show(message):                                  # topic: /DF/<scene>/controller or /DF/<scene>/controller/sensors
        scene = message.topic.split("/controller")[0].split("/")[-1]
        kind = "state" if message.topic.endswith("/sensors") else "EVENT"
        print("[%s] %s  %s" % (folders.get(scene, scene), kind, message.payload.decode()), flush=True)

    connect(BROKER, NETWORK["MQTT"]["base_topic"] + "/#", show).loop_start()


def start_line(folder):
    """starts the orchestrator of the line; when it is ready, opens the scene; at the end saves the run in its folder logs"""
    line, scene = LINES[folder]
    result = ""
    process = subprocess.Popen([sys.executable, "-u", "orchestrator/orchestrator.py", "%s/%s.json" % (folder, line)],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for text in process.stdout:
        if not text.startswith(("state", "send", "step")):      # shown by show_messages, or in the log
            print("[%s] %s" % (folder, text), end="", flush=True)
        if text.startswith(("END", "FAULT")):
            result = text.split()[0]
        if text.startswith("Orchestrator ready"):
            result = "STOPPED"                                  # until END or FAULT
            webbrowser.open(VEBJS.format(web=WEB, folder=folder, scene=scene))
    print("[%s] orchestrator closed" % folder, flush=True)
    if result:
        run = "%s/logs/%s_%s" % (folder, time.strftime("%Y-%m-%d_%H-%M-%S"), result)
        os.makedirs(run)
        for file in (scene + "_log.csv", scene + ".json", line + ".json"):   # results and conditions
            shutil.copy(folder + "/" + file, run)


def start(folders):
    """starts the lines of these folders and waits for CTRL+C"""
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    start_web_server(Handler)
    start_broker()
    show_messages()
    for folder in folders:
        threading.Thread(target=start_line, args=(folder,), daemon=True).start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopped")


if __name__ == "__main__":
    start(LINES)
