# Guide to folders and files

## Folders

```
serve.py             starts everything on your computer
network.json         addresses and ports
requirements.txt     Python packages to install
orchestrator/        the same for every line
   orchestrator.py      decides when every machine moves
   broker/              settings of Mosquitto, the program that delivers the MQTT messages
   models/              3D models of the machines
line_std/            pick and place line
line_amr/            line with AMRs
experiments/         11 copies of the two lines, each one with a change and its own serve.py
```

## Files of a line

Every line has the same files in its folder. To change a line, change these files and not `orchestrator.py`.

| File | What it contains |
|---|---|
| `PAYLOAD&LINES_<line>.json` | the **rules**: when every machine moves and with which values |
| `<scene>.json` | the **scene**: machines, positions and movements (StateCharts) |
| `<scene>_anim.json` | what the Play button does: it starts the Controller |
| `<scene>_env.json` | cameras, lights and physics |
| `<scene>_web.json` | the scene for the links of GitHub, not used on your computer |

`<scene>` is `DFE_03_std` for the pick and place line and `DFE_03_amr_mqtt` for the line with AMRs.
How a rule is written is explained by the comments of `orchestrator.py`, sections 1 and 3.

## Excel file

**When:** the orchestrator creates it by itself at the end of every run, when END or FAULT appears. If the run is closed with `CTRL+C` it is not created.

**Name:** name of the scene + `_activities.xlsx`.

| Run | File |
|---|---|
| Pick and place line | `line_std/excel/DFE_03_std_activities.xlsx` |
| Line with AMRs | `line_amr/excel/DFE_03_amr_mqtt_activities.xlsx` |
| Experiment | same names, in the folder `excel` of the experiment, with a copy in `experiments/results/` |
| From a link | button "Excel file" at the end of the run |

**What it contains:**

- sheet `Activities`: what every machine did, with start, end, duration and number of the part;
- sheet `Summary`: END or FAULT, total time and how long every machine moved.

Every run writes the file again: to keep it, copy it to another folder. Close it in Excel before the run ends, otherwise it cannot be saved.

## Other files created by a run

| File, in the folder of the line | What it contains |
|---|---|
| `<scene>_log.csv` | all the messages and the steps with their time, written again at every run |
| `logs/<date>_<END or FAULT>/` | log, scene and rules of a run: these are kept |
