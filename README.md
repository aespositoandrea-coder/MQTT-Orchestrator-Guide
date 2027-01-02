# MQTT orchestrator for production lines

One Python program, `orchestrator.py`, controls a production line in VEB.js with MQTT messages. It reads the machines from the scene and the rules from a JSON file, so it is the same for every line.
First part of the project: [DFE-project-work](https://github.com/aespositoandrea-coder/DFE-project-work). Rules, addresses and new lines: [GUIDE.md](GUIDE.md).

Digital Factory, Prof. M. Urgo and W. Terkaj, Politecnico di Milano, A.Y. 2026/27. Author: Andrea Esposito.

## Start a scene from GitHub

Open a link in Chrome or Edge on a computer, wait for "Ready" (about 30 s), press **Play** and keep the page visible. Nothing to install.

| Scene | Link | It ends with |
|---|---|---|
| Pick and place line | [Open](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=line_std) | END |
| Line with AMRs | [Open](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=line_amr) | END |
| AMRs: four nodes of the route moved | [Open E03](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E03) | END |
| AMRs: one node added | [Open E04](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E04) | END |
| AMRs: nodes connected in another way | [Open E05](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E05) | END |
| AMRs: one AMR more | [Open E06](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E06) | END |
| AMRs: one AMR less | [Open E07](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E07) | END |
| Pick and place: one conveyor more | [Open E08](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E08) | END |
| Pick and place: conveyor B2 does not answer | [Open E09](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E09) | FAULT |
| Pick and place: PP does not take the part | [Open E10](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E10) | FAULT |
| Pick and place: one part missing | [Open E11](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E11) | FAULT |
| Pick and place: one part blocked on B2 | [Open E12](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E12) | FAULT |
| AMRs: one part lost during the transport | [Open E13](https://aespositoandrea-coder.github.io/MQTT-Orchestrator-Guide/?line=E13) | FAULT |

### Limits of the links

GitHub Pages only gives files, it cannot run a server. For this reason:

- **No broker of its own:** the messages pass through a public broker on the internet, `broker.hivemq.com`, port 8884. Delays change from 20 ms to more than 0.5 s, so the times of a run are not reliable and a line can stop with a FAULT: press "Run again".
- **No Python on a server:** `serve.py` is not used, and `orchestrator.py` runs in the browser of who opens the link.
- **Scenes slightly different:** because of the delays, the sensor in front of a robot also stops its conveyor by itself.
- **Nothing can be changed,** and everybody can read the messages of the public broker.
- It needs `digital-factory.io`, `cdn.jsdelivr.net` and `pypi.org`: the network of a university or of a company can block them or the port 8884.

To change a line or to measure its times use your computer.

## Run on your computer (Windows)

Install, only once:

1. [Python 3](https://www.python.org/downloads/), [Visual Studio Code](https://code.visualstudio.com/) with the Python extension and [Mosquitto](https://mosquitto.org/download/) in its default folder. [Download this repository](https://github.com/aespositoandrea-coder/MQTT-Orchestrator-Guide/archive/refs/heads/main.zip) and extract it.
2. Download [mkcert](https://github.com/FiloSottile/mkcert/releases), rename it `mkcert.exe` and put it in `orchestrator\broker`.
3. In a terminal, in the folder of the repository:
   ```
   python -m pip install -r requirements.txt
   cd orchestrator\broker
   .\mkcert.exe -install
   .\mkcert.exe -cert-file certs\localhost.pem -key-file certs\localhost-key.pem localhost 127.0.0.1
   ```
   The certificates are personal: **do not upload them**.

Run:

1. Open `serve.py` in VS Code and press the run button: it starts broker, web server and orchestrators, and opens the two lines. If the browser asks to reach devices on the local network, allow it. For an experiment open the `serve.py` in its folder, one at a time.
2. Press **Play** in VEB.js and keep the page visible until END or FAULT.
3. To stop: `CTRL+C` in the terminal.

### Ports

As downloaded, nothing has to be changed. If a port is already in use, write another number. The ports are **not in `serve.py`**, which reads them from `network.json`:

| Port | What it is for | `network.json` | The same number in `orchestrator\broker\mosquitto.conf` |
|---|---|---|---|
| **8000** | web server: gives scenes and 3D models to VEB.js | line 9, `"web": "http://localhost:8000"` | - |
| **9001** | broker for VEB.js | line 3, `"broker": "wss://127.0.0.1:9001/mqtt"` | line 8, `listener 9001 127.0.0.1` |
| **1883** | broker for the orchestrator | line 8, `"broker": "mqtt://127.0.0.1:1883"` | line 13, `listener 1883 127.0.0.1` |

After a change of 9001 or 1883 close the broker with `Stop-Process -Name mosquitto`, then start `serve.py` again.

## Files

| File or folder | What it is for |
|---|---|
| `serve.py` | starts everything on your computer |
| `network.json` | addresses and ports |
| `requirements.txt` | Python packages |
| `orchestrator/orchestrator.py` | the orchestrator, the same for every line |
| `orchestrator/broker/` | configuration of the broker Mosquitto and certificates |
| `orchestrator/models/` | 3D models |
| `line_std/`, `line_amr/` | the two lines: scene for VEB.js (`DFE_03_*.json`) and rules (`PAYLOAD&LINES_*.json`) |
| `experiments/` | the 11 experiments, each one with its scene, its rules and its `serve.py` |
| `GUIDE.md` | syntax of the rules, addresses, how to change or add a line |
| `index.html`, `network_web.json`, `*_web.json`, `orchestrator/orchestrator_web.js`, `orchestrator/make_web_scenes.py` | only for the links |
