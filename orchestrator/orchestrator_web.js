// Runs orchestrator.py in the browser: it takes the place of "python orchestrator.py". The page is index.html.
// Pyodide is Python for the browser. MQTT.js carries the messages, because a page cannot open the connection of paho-mqtt.
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
import mqtt from "https://cdn.jsdelivr.net/npm/mqtt@5.18.1/dist/mqtt.esm.js";

const say = text => postMessage({ text });                        // a line in the log of the page
const stop = error => say(String(error.message || error).trim().split("SystemExit: ").pop());

async function start({ site, folder, file }) {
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
    const network = JSON.parse(await copy("network_web.json", "/network.json"));
    const line = JSON.parse(await copy(folder + "/" + encodeURIComponent(file), "/line/line.json"));
    line.PAYLOAD = line.PAYLOAD.map(value => network.PAYLOAD.find(web => web.to == value.to && web.event.type == value.event.type) || value);
    python.FS.writeFile("/line/line.json", JSON.stringify(line));
    const scene = line.scene.replace(".json", "");
    await copy(folder + "/" + scene + ".json", "/line/" + scene + ".json");

    python.runPython("import sys; sys.path.insert(0, '/orchestrator')");
    const orchestrator = python.pyimport("orchestrator");
    orchestrator.load("/line/line.json");                         // machines, route, grafcets, check

    // the broker is public: a different name of the scene for every visitor, so that nobody receives the messages of the others
    const name = scene + "_" + Math.random().toString(36).slice(2, 10);
    const topic = network.MQTT.base_topic + "/" + name + "/controller";
    orchestrator.line.set("topic", topic);

    const client = mqtt.connect(network.MQTT.broker, { protocolVersion: 4, reconnectPeriod: 0 });
    orchestrator.client = { publish: (to, text) => client.publish(to, text) };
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
    client.on("message", (from, payload) => run(() => orchestrator.on_message(python.toPy(JSON.parse(payload.toString())))));
    client.on("error", stop);
    client.on("close", () => { if (!orchestrator.over) { clearInterval(cycle); say("Connection with the broker lost: open the page again"); } });
    client.on("connect", () => client.subscribe(topic + "/sensors", () => {
        say("Orchestrator ready on " + network.MQTT.broker + " " + topic + " - press Play in the scene");
        cycle = setInterval(() => run(() => orchestrator.run_line()), 10);
        postMessage({ scene, name });                             // now the page opens the scene
    }));
}

onmessage = message => start(message.data).catch(stop);
