"""
run_experiment.py - runs one experiment with the orchestrator, the broker and the 3D models of the main folder.

Every experiment has its own serve.py: open it in the folder of the experiment, press the run button, then press Play in
VEB.js and wait for END or FAULT. This file can also be run alone, it asks the number of the experiment. The result is
added to results.csv; the log, the Excel file, the scene and the rules of the run are copied to
results/<experiment>_<date>. The experiments are in experiments.json, the files of each one are in its folder.
orchestrator.py is never changed: its checksum (MD5) is written in results.csv.
"""
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)                                         # the main folder
ORCHESTRATOR = os.path.join(PROJECT, "orchestrator", "orchestrator.py")
sys.path.insert(0, PROJECT)
import serve                                                            # serve.py of the main folder

EXPERIMENTS = json.load(open(os.path.join(HERE, "experiments.json"), encoding="utf-8"))


def choose(experiments):
    numbers = {int(experiment["id"][1:]): experiment for experiment in experiments}             # E03 is the number 3
    for number, experiment in numbers.items():
        print("%3d  %s" % (number, experiment["title"]))
    while True:
        answer = input("Number of the experiment: ").strip()
        if answer.isdigit() and int(answer) in numbers:
            return numbers[int(answer)]


def seconds_from_play(log):
    """time between the state "started" of the Controller and the end of the run, from the log"""
    play = end = None
    for seconds, kind, text in csv.reader(open(log, encoding="utf-8")):
        if play is None and '"Controller"' in text and '"started"' in text:
            play = float(seconds)
        if kind in ("END", "FAULT"):
            end = float(seconds)
    return round(end - play, 1) if play is not None and end is not None else ""


def run(experiment):
    folder = os.path.join(HERE, experiment["folder"])
    process = subprocess.Popen([sys.executable, "-u", ORCHESTRATOR, os.path.join(folder, experiment["rules"] + ".json")],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    result = ""
    for text in process.stdout:
        if not text.startswith(("state", "send", "step")):              # shown by show_messages
            print("[%s] %s" % (experiment["id"], text), end="", flush=True)
        if text.startswith("Orchestrator ready"):
            webbrowser.open(serve.VEBJS.format(web=serve.WEB, folder="experiments/" + experiment["folder"], scene=experiment["scene"]))
        if text.startswith(("END", "FAULT")):
            result = text.strip()
    if result:
        save(experiment, folder, result)
    else:
        print("The run is not complete: nothing saved")


def save(experiment, folder, result):
    log = os.path.join(folder, experiment["scene"] + "_log.csv")
    excel = os.path.join(folder, "excel", experiment["scene"] + "_activities.xlsx")
    copy = os.path.join(HERE, "results", "%s_%s" % (experiment["id"], time.strftime("%Y-%m-%d_%H-%M-%S")))
    os.makedirs(copy)
    for file in (log, excel, os.path.join(folder, experiment["scene"] + ".json"), os.path.join(folder, experiment["rules"] + ".json")):
        if os.path.exists(file):
            shutil.copy(file, copy)
    row = [experiment["id"], experiment["title"], time.strftime("%Y-%m-%d %H:%M"), result, seconds_from_play(log),
           "yes" if result.startswith(experiment["expected"]) else "NO", hashlib.md5(open(ORCHESTRATOR, "rb").read()).hexdigest()]
    path = os.path.join(HERE, "results.csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as file:
        table = csv.writer(file, delimiter=";")
        if new:
            table.writerow(["Experiment", "Title", "Date", "Result", "Seconds from Play", "As expected", "MD5 of orchestrator.py"])
        table.writerow(row)
    print("\nRESULT    %s\nEXPECTED  %s\nTIME      %s s from Play\nSaved in  results.csv and %s" %
          (result, experiment["expected"], row[4], os.path.relpath(copy, HERE)))


def start(name):
    """runs the experiment that is in the folder name"""
    if not serve.is_here(serve.WEB):
        sys.exit("The files of the experiments are on this computer: write http://localhost:8000 in network.json, python, web")
    chosen = [experiment for experiment in EXPERIMENTS if experiment["folder"] == name][0]
    print("\n%s  %s\n     changed   %s\n     expected  %s\n" % (chosen["id"], chosen["title"], chosen["change"], chosen["expected"]))
    os.chdir(PROJECT)                                                   # the web server gives the files of the main folder
    serve.LINES = {chosen["id"]: (chosen["rules"], chosen["scene"])}    # name of the messages in the terminal: [E03]
    serve.start_web_server(serve.Handler)
    serve.start_broker()
    serve.show_messages()
    run(chosen)


if __name__ == "__main__":
    start(choose(EXPERIMENTS)["folder"])
