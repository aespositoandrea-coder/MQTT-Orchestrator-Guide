// Runs orchestrator.py in the browser: it takes the place of "python orchestrator.py". The page is index.html.
// Pyodide is Python for the browser. MQTT.js carries the messages, because a page cannot open the connection of paho-mqtt.
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
import mqtt from "https://cdn.jsdelivr.net/npm/mqtt@5.18.1/dist/mqtt.esm.js";

const say = text => postMessage({ text });                        // a line in the log of the page
const stop = error => say(String(error.message || error).trim().split("SystemExit: ").pop());

async function start({ site, line, folder, file }) {
    say("Loading Python ...");
    const python = await loadPyodide({ stdout: say, stderr: say });
    await python.loadPackage("micropip");
    await python.pyimport("micropip").install(["paho-mqtt", "openpyxl"]);

    const copy = async (from, to) => {                            // the files of the repository, for Python
        const text = await (await fetch(site + from)).text();
        python.FS.writeFile(to, text);
        return text;
    };
    python.FS.mkdirTree("/orchestrator");
    python.FS.mkdirTree("/line");
    await copy("orchestrator/orchestrator.py", "/orchestrator/orchestrator.py");
    const network = JSON.parse(await copy("orchestrator/web/network_web.json", "/network.json"));
    const scene = JSON.parse(await copy(folder + "/" + encodeURIComponent(file), "/line/line.json")).scene.replace(".json", "");
    const { assets } = JSON.parse(await copy("orchestrator/web/scenes/" + line + ".json", "/line/" + scene + ".json"));        // see make_web_scenes.py

    python.runPython("import sys; sys.path.insert(0, '/orchestrator')");
    const orchestrator = python.pyimport("orchestrator");
    orchestrator.load("/line/line.json");                         // machines, route, grafcets, check

    // the broker is public: a different name of the scene for every visitor, so that nobody receives the messages of the others
    const name = scene + "_" + Math.random().toString(36).slice(2, 10);
    const topic = network.MQTT.base_topic + "/" + name + "/controller";
    orchestrator.line.set("topic", topic);

    const client = mqtt.connect(network.MQTT.broker, { protocolVersion: 4, reconnectPeriod: 0 }), qos = network.MQTT.QoS;
    orchestrator.client = { publish: (to, text) => client.publish(to, text, { qos }) };

    // VEB.js does not subscribe again if it opens the scene before it is connected, and then it receives nothing. So, before Play,
    // a conveyor is asked to move at speed 0: if it answers the line is ready, if not the page opens the scene again. The same if no
    // state arrives in 30 s (then 60 s, 120 s ...): VEB.js waits for the broker 4 s only, and while it loads the scene they can be too few.
    const conveyor = assets.find(asset => asset.statechart && asset.type.endsWith("#Conveyor"));
    const ask = type => client.publish(topic, JSON.stringify({ to: conveyor.statechart.id, event: { type, payload: [{ variable: "velocity", value: [0, 0, 0] }] } }), { qos });
    let ready = false, wait, patience = 30000;
    const open = () => {                                          // the page opens the scene
        postMessage({ scene, name });
        wait = setTimeout(open, patience);
        patience *= 2;
    };
    const prove = ({ id, state }) => {
        if (id == "Controller") {
            clearTimeout(wait);
            if (state != "idle") ready = true;                    // Play already pressed: nothing more to prove
            else wait = setTimeout(() => { ask("move"); wait = setTimeout(open, 4000); }, 1500);
        } else if (id == conveyor.id && state == "moving") {
            clearTimeout(wait);
            ready = true;
            ask("stop");
            postMessage({ ready });
        }
    };
    let cycle;
    const run = action => {                                       // as the loop of main() in orchestrator.py
        if (orchestrator.over) return;
        try { action(); } catch (error) { clearInterval(cycle); client.end(); return stop(error); }
        if (!orchestrator.over) return;
        clearInterval(cycle);
        orchestrator.save_excel();
        const excel = scene + "_activities.xlsx", log = scene + "_log.csv";
        postMessage({ over: orchestrator.over, files: { [excel]: python.FS.readFile("/line/excel/" + excel), [log]: python.FS.readFile("/line/" + log) } });
        setTimeout(() => client.end(), 1000);
    };
    client.on("message", (from, payload) => {
        const message = JSON.parse(payload.toString());
        run(() => orchestrator.on_message(python.toPy(message)));
        if (!ready) prove(message);
    });
    client.on("error", stop);
    client.on("close", () => { if (!orchestrator.over) { clearInterval(cycle); say("Connection with the broker lost: open the page again"); } });
    client.on("connect", () => client.subscribe(topic + "/sensors", { qos }, () => {
        say("Orchestrator ready on " + network.MQTT.broker + " " + topic);
        cycle = setInterval(() => run(() => orchestrator.run_line()), 10);
        open();
    }));
}

onmessage = message => start(message.data).catch(stop);
