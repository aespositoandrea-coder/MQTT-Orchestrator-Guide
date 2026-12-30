# MQTT - who is the broker and who are the clients

The ports of the broker are in mosquitto.conf; the addresses used by the clients are in network.json (main folder). If a port changes, change both.

BROKER = Mosquitto, on this PC (this folder). It decides nothing: it receives every message published on a topic
and forwards it to the clients subscribed to that topic. serve.py starts it if it is not running
(start_broker.ps1) and it stays on; stop it with `Stop-Process -Name mosquitto`.
```
  port 1883  plain MQTT, for the orchestrators (Python, paho-mqtt), on this PC only
  port 9001  secure WebSocket (wss), for VEB.js: a browser speaks MQTT only over WebSocket and the VEB.js page is
             https, so it accepts only wss -> certificate for localhost made by mkcert (certs\, see "Install" in the README of the main folder)
```

## CLIENTS (they never talk to each other directly, everything passes through the broker):
```
  1. the VEB.js scene in the browser
       publishes   the states of the assets   on <base>/<scene>/controller/sensors   e.g. {"id": "SensorPick", "state": "Detecting"}
       subscribes  to the commands             on <base>/<scene>/controller           e.g. {"to": "stB1", "event": {"type": "move", "payload": []}}
  2. the orchestrator (orchestrator\orchestrator.py, the same program for every line)
       subscribes  to the states, publishes the commands (the opposite of the scene)
  <base> = base_topic of network.json (/DF), <scene> = name of the scene file, e.g. DFE_03_std
```

serve.py (main folder) is the web server (port 8000) that gives VEB.js the scene files and the 3D models. It is also a
client that only listens: it prints on the terminal every message under <base>.

Files: mosquitto.conf (ports and certificate), start_broker.ps1, mkcert.exe, certs\ (do NOT upload certs\ to GitHub).
