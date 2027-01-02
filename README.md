# MQTT orchestrator for production lines

One Python program, `orchestrator.py`, controls a production line in VEB.js with MQTT messages.
First part of the project: [DFE-project-work](https://github.com/aespositoandrea-coder/DFE-project-work). Folders, files and Excel file: [GUIDE.md](GUIDE.md). Report: [DFE_03_Report.pdf](DFE_03_Report.pdf).

Author: Andrea Esposito.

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

- **No broker of its own:** the messages pass through a public broker on the internet, `broker.hivemq.com`, port 8884. Delays change from 20 ms to more than 0.5 s, so the times of a run are not reliable and a line can stop with a FAULT, in this case press "Run again".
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
   python -m pip install paho-mqtt openpyxl
   cd orchestrator\broker
   mkdir certs
   .\mkcert.exe -install
   .\mkcert.exe -cert-file certs\localhost.pem -key-file certs\localhost-key.pem localhost 127.0.0.1
   ```
   The certificates are personal: **do not upload them**.

Run:

1. Every scene has its own `serve.py`: open the one in its folder (`line_std`, `line_amr` or a folder of `experiments`) in VS Code and press the run button. It starts broker, web server and orchestrator, and opens the scene. If the browser asks to reach devices on the local network, allow it. Run one at a time; to have the two lines together use the `serve.py` of the main folder.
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
| `orchestrator/` | the orchestrator `orchestrator.py`, the same for every line, with the broker |
| `models/` | the 3D models of all the scenes |
| `line_std/` | pick and place line: scene, rules and its `serve.py` |
| `line_amr/` | line with AMRs: scene, rules and its `serve.py` |
| `experiments/` | the 11 experiments: scene and rules of each one, with its `serve.py` |
| `serve.py` | starts the two lines together; the other `serve.py` files use it |
| `network.json` | addresses and ports |
| `GUIDE.md` | files in detail and Excel file |
| `DFE_03_Report.pdf` | the report: choices, GRAFCET, experiments and results |
| `index.html`, `orchestrator/web/` | only for the links, not in the ZIP |
