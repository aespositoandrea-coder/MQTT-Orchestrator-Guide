# Guide to folders and files

## Folders

```
orchestrator/        the same for every line
   orchestrator.py      decides when every machine moves
   broker/              settings of Mosquitto, the program that delivers the MQTT messages
models/              3D models of all the scenes
line_std/            pick and place line
line_amr/            line with AMRs
experiments/         11 copies of the two lines, each one with a change
serve.py             starts the two lines together
network.json         addresses and ports
```

`index.html` and `orchestrator/web/` are only for the links of GitHub.

## Files of a line

Each folder of a line or of an experiment has these files. To change a line, change the first two and not `orchestrator.py`.

| File | What it contains |
|---|---|
| `DFE_03_....json` | the **scene**: machines, positions and movements (StateCharts) |
| `PAYLOAD&LINES_....json` | the **rules**: when every machine moves and with which values |
| `DFE_03_..._anim.json` | what the button Play does: it sends `start` to the scene |
| `DFE_03_..._env.json` | cameras, lights and background |
| `serve.py` | starts this scene: open it and press the run button |

How a rule is written is explained by the comments of `orchestrator.py`, sections 1 and 3.

## Excel file

**When:** the orchestrator creates it by itself at the end of every run, when END or FAULT appears. If the run is closed with `CTRL+C` it is not created.

**Name:** name of the scene + `_activities.xlsx`. The folder `excel` is created at the first run.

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

For an experiment the result is also added to `experiments/results.csv`, and log, Excel file, scene and rules are copied to `experiments/results/`. Close `results.csv` in Excel before the next run.
