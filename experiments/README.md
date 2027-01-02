# Experiments

Each folder is a copy of `line_std` or `line_amr` with one change. Orchestrator, broker, addresses and 3D models are the ones of the main folder.

**On your computer:** close any other `serve.py`, open the `serve.py` in the folder of the experiment, press the run button, then Play in VEB.js. At the end the result is added to `results.csv`, and log, Excel file, scene and rules are copied to `results/` (close `results.csv` in Excel before the next run).

**From GitHub:** see the links in the [main page](../README.md).

| | What changes | Expected result | Simulation [s] | VEB.js [s] |
|---|---|---|---|---|
| E03 | scene: position of N3, N4 (z 1750 -> 1950) and of N5, N6 (x -450 -> -600) | END 10 parts in the box | 84.6 | 91.1 |
| E04 | scene: new node N8 (1900, -1548.5) between N1 and N2; successors of N1 | END 10 parts in the box | 85.1 | 91.8 |
| E05 | scene: as E03, and successors of N3 from N4 to N5 (N4 is no longer in the route) | END 10 parts in the box | 84.6 | 90.3 |
| E06 | scene: new asset AMR4 (copy of AMR3) at the node N7 | END 10 parts in the box | 84.6 | 89.3 |
| E07 | scene: asset AMR3 removed | END 10 parts in the box | 110.4 | 121.1 |
| E08 | scene: conveyor B2M (304 mm) with SensorZ2M between B2 and B2E, 23 assets after it moved by 304 mm; rules: 1 line in PAYLOAD, 1 new row and 1 changed in LINES | END 10 parts in the box | 82.3 | 84.3 |
| E09 | scene: the StateChart of B2 receives move but does not change state | FAULT B2 does not answer | 3.0 | 3.0 |
| E10 | scene: the fingers of PP do not close (grip1_Finger1, grip1_Finger2 = open position) | FAULT PP did not take the part at SensorPick | 5.2 | 5.3 |
| E11 | scene: part_10 removed, the lot is still 10 | FAULT no part arrives at SensorPick | 49.5 | 50.2 |
| E12 | scene: a fixed block (Obstacle) on B2 at x = 1000 | FAULT no part arrives at SensorStop | 30.6 | 30.6 |
| E13 | scene: load of AMR1 = 1 at the start, but no part is on it | FAULT a part of AMR1 is not in the box | 24.4 | 19.6 |

Without changes: pick and place line 80.3 s in simulation and 84.3 s in VEB.js, line with AMRs 84.6 s and 88.7-92.9 s. The times are from Play; the ones in VEB.js were measured on 30 December 2026 with the public broker.

| File | What it is for |
|---|---|
| `run_experiment.py` | the program used by every `serve.py` of this folder |
| `experiments.json` | list of the experiments |
| `results_simulation.csv`, `results_vebjs.csv` | results |
