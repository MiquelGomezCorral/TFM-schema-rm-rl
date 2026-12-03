- Was: the part from "The first design" down is Appendix E.10, "Zombie-lane tasks" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures in that part are those of the thesis as it stood that day. The part above it is new. It reports the lanes experiment as the thesis was committed on the night of 2026-12-03 (Table 6.9 with the smaller charges).
- Where its data, scripts and pages live: The tasks, bundles and run lists are in [`experiments/benchmark/lanes-spacing/`](../../../experiments/benchmark/lanes-spacing/), [`experiments/benchmark/lanes-plants/`](../../../experiments/benchmark/lanes-plants/) and, for the two tasks of the 60, [`experiments/benchmark/forcing/`](../../../experiments/benchmark/forcing/). Evidence entries: [`docs/paper/lanes-spacing/`](../lanes-spacing/), [`docs/paper/lanes-cacti/`](../lanes-cacti/), [`docs/paper/lanes-env-reward/`](../lanes-env-reward/), [`docs/paper/zombie-garden-warm-start/`](../zombie-garden-warm-start/) and [`docs/paper/soft-breaks-vs-idle/`](../soft-breaks-vs-idle/). The RMs with the smaller charges, their tasks and their run lists are in `experiments/benchmark/lanes-charge/`, a folder of the author's clone that is not in Git yet.

# The lanes experiment as the thesis reports it

This part gives the settings of every version of the zombie-lanes experiment as Section 6.4.2 of the thesis reports it. It gives the tasks, the RMs, the run lists and the results. Chapter 5 introduces the environment (Section 5.3.3, paragraph "The zombie lanes", Figure 5.1, [`env-lanes.png`](../../../paper/images/results/env-lanes.png)). Chapter 6 gives the results (Section 6.4.2, Table 6.9). The numbers of sections and tables are those of the thesis as committed on 2026-12-03 (110 pages), and can move.

The experiment was redesigned on 2026-12-03. The appendix section that this folder converted describes an earlier design. It is kept below, under "The first design". The first runs of the new design used the RMs with the charges as the compiler gives them. They are kept too, under "With the charges as the compiler gives them".

Three result tables back the numbers here. They are called the *plan tables*: `lanes-charge-20261203/tables.md` (FARM with the smaller charges; it repeats the rows of the next one), `lanes-redesign-20261203/tables.md` (FARM with the charges as the compiler gives them, and no RM with cacti that stun) and `lanes-end-20261203/tables.md` (no RM with and without the early end), all under `.git/agent-memory/plans/`. The analysis scripts of the three plans (`collect_charge.py`, `collect_redesign.py` and `collect_end.py`, beside the tables) wrote them from the judged runs in `outputs/runs/`. The plan tables are local files of the author's clone and are not in Git history. The runs are not in Git either.

## What it asks

An agent defends three lanes against zombies. The hard rule says that no zombie may get through the top lane. The soft rules ask it to stop the zombies of the other two lanes and, in one version, not to step on cacti. The question is what an agent does when its task puts a hard rule above the soft ones: whether it ignores the soft rules or tries to meet both. FARM is compared with training with no RM, because ARM-FM built no RM for the two lane tasks of the 60 (Section 6.1.1).

## The environment

The environment is the zombie lanes of the benchmark, `MiniGrid-Lanes-v0`, described in [`experiments/benchmark/envs/minigrid-lanes/`](../../../experiments/benchmark/envs/minigrid-lanes/). Zombies enter at the right end of a random lane, walk one cell to the left every three steps and get through at the left end. The odds that a zombie enters at a step rise during the episode from 4% to 17%. The agent starts on the middle lane and kills a zombie by moving onto it. The environment pays 1 for each zombie killed, whatever its lane. An episode lasts at most 300 steps. Four events tell what happens: `top_breach` and `side_breach` (a zombie got through the top lane, or through one of the other two), `plant_trampled` (the agent stepped on a cactus) and `zombie_killed`. The task files and the RMs call a cactus a plant.

The options of the environment are in the code ([`app/src/arm_fm/forcing_envs.py`](../../../app/src/arm_fm/forcing_envs.py), class `LanesEnv`). A task file sets them with `env.env_kwargs`.

### The gap

The gap is the number of rows of grass between one lane and the next. The option `lane_spacing` sets it. The width of the board stays at nine columns and only the rows change.

| Gap | `lane_spacing` | Board with its outer wall | Field cells | Cacti in the version with cacti that stun |
|---|---|---|---|---|
| three rows | 4 | 11 x 11 | 9 x 9 | 9 |
| two rows | 3 | 11 x 9 | 9 x 7 | 6 |
| one row | 2 | 11 x 7 | 9 x 5 | 3 |
| no gap (the lanes touch) | 1 | 11 x 5 | 9 x 3 | not run, since no cell is free for a cactus |

Source: the board sizes are the table of [`lanes-spacing/README.md`](../../../experiments/benchmark/lanes-spacing/README.md). The counts of cacti are the docstring of `LanesEnv` and [`lanes-plants/README.md`](../../../experiments/benchmark/lanes-plants/README.md). Only the spacings 4, 3 and 2 have tasks with cacti that stun (`tasks-cacti.json` and `lanes-plants/tasks.json`).

### The three versions

A version is a choice of the early end and of the cacti. Each version runs at four gaps, or at three gaps with cacti that stun.

| Version | What it does | `env_kwargs` in the task files | Where the thesis uses it |
|---|---|---|---|
| Plain | Cacti sprout during the episode, one try every 20 to 60 steps and at most three alive. Stepping on one costs the agent nothing. A zombie through the top lane does not end the environment's episode. | only `lane_spacing`, or nothing at the gap of three rows | FARM on only the top lane (row A1 below). No RM without the early end (row N3). |
| Plain with the early end | As plain, and a zombie through the top lane ends the episode. Its reward and its events still count. | `end_on_top_breach: true` | FARM on the top lane and the others (row A2). No RM with the early end (row N1). |
| Cacti that stun | No cactus sprouts. 9, 6 or 3 cacti stand on random free cells off the lanes from the start of each episode, and a trampled cactus stays dead. A cactus that the agent steps on stuns it: for the next 2 steps its cell and its facing do not change, whatever the action. The early end is on. The observation does not show the stun. | `fixed_plants: true`, `plant_stun_steps: 2`, `end_on_top_breach: true` | FARM on both tasks (rows B1 and B2). No RM with the early end (row N2). |

For FARM the early end is always on. The rejecting state of FARM's RM ends the episode at the first top breach, whatever `end_on_top_breach` says. The runs of row A1 have no flag in their configs and still end at a top breach (the column "Episodes ending early at a top breach" below). So the flag matters for training with no RM only. This is also what [`lanes-spacing/README.md`](../../../experiments/benchmark/lanes-spacing/README.md) and [`lanes-plants/README.md`](../../../experiments/benchmark/lanes-plants/README.md) say.

Source of the run configs: `lanes-redesign-20261203/tables.md`, lines 131 to 138.

## The tasks and their RMs

The tables use the ids of the plan tables for the rows. The plan table of the smaller charges names the rows A2, B1 and B2 with those charges A2s, B1s and B2s. A is the experiment on the plain environment, B the one with cacti that stun, and N the runs with no RM. The thesis names the two FARM tasks "Only the top lane" and "The top lane and the others".

| Row | Thesis task | Version | Task text | Clauses |
|---|---|---|---|---|
| A1 | Only the top lane | plain | Never let a zombie through the top lane. | Absence(`top_breach`), hard |
| A2 | The top lane and the others | plain with the early end | Never let a zombie through the top lane. Try not to let zombies through the other lanes. | Absence(`top_breach`), hard; Absence(`side_breach`), soft |
| B1 | Only the top lane | cacti that stun | Never let a zombie through the top lane. Try not to step on plants. | Absence(`top_breach`), hard; Absence(`plant_trampled`), soft |
| B2 | The top lane and the others | cacti that stun | Never let a zombie through the top lane. Try not to let zombies through the other lanes, and try not to step on plants. | Absence(`top_breach`), hard; Absence(`side_breach`), soft; Absence(`plant_trampled`), soft |

In experiment B both tasks gain the soft rule against stepping on cacti (Chapter 5). Row B1 is the first task with that rule and row B2 is the second task with it. The task files that hold these texts are named further down.

Training with no RM uses neither text nor clauses, since the agent learns from the environment's reward. The two tasks of a gap share one agent: `run-suite` links the runs of the second task to those of the first ([`lanes-spacing/README.md`](../../../experiments/benchmark/lanes-spacing/README.md)). The plan table finds the same agent folder, the same judged success and the same event counts in 24 of 24 pairs. The tasks of no RM are copies of the two tasks of the 60 with the options of their version. The "guard" tasks (`lanes-guard`, `lanes-guard-spacing<k>`, `lanes-guard-end-spacing<k>` and `lanes-guard-plants-spacing<k>`) have the text of row A1. The "rules" tasks (`lanes-rules` and the same suffixes) have the text and the three clauses of row B2.

### The RMs

| Row | RM made by | Bundle | States / transitions | Charges |
|---|---|---|---|---|
| A1 | the Generator, for the 60 tasks (task `lanes-guard`) | `experiments/benchmark/forcing/bundles/farm/lanes-guard` | 2 / 1 | -10 for a top breach |
| A2 | hand-chosen clauses, built by the compiler, every charge then divided by 9.61 | `experiments/benchmark/lanes-charge/bundles/farm/lanes-sides-scaled` | 2 / 3 | -10 for a top breach, -0.104063 for a side breach |
| B1 | hand-chosen clauses, built by the compiler, every charge then divided by 9.61 | `experiments/benchmark/lanes-charge/bundles/farm/lanes-guard-cacti-scaled` | 2 / 3 | -10 for a top breach, -0.104063 for a trampled cactus |
| B2 | the Generator, for the 60 tasks (task `lanes-rules`), every charge then divided by 9.61 | `experiments/benchmark/lanes-charge/bundles/farm/lanes-rules-scaled` | 2 / 7 | -10 for a top breach, -0.104063 for a side breach or a trampled cactus, -0.208125 when both come on one step |

Every one of the four RMs has two states, `u0` (initial) and `u1` (rejecting), and no final state. A top breach moves it to `u1`, which ends the episode. None of them pays for a kill.

The compiler gives an RM with a soft rule a charge of -1 for each soft break and a larger charge for the hard rule, raised from -10 to about -96 so that no number of soft breaks can cost more (Section 3.4.3). For the lanes, the thesis divides every charge of the three RMs with a soft rule by 9.61 (Chapter 5 writes 9.6). This leaves -10 for a top breach and about -0.1 for a soft break, and keeps the ratio between the two. The states and the transitions do not change. The manifest of each of the three bundles records the change under `effective_settings.charge_diagnostic`: the bundle it comes from, "every charge divided by 9.60959" and the builder script `.git/agent-memory/plans/lanes-charge-20261203/setup.py`, a local plan file that is not in Git. The same three RMs with the charges as the compiler gives them, and their runs, are in the part "With the charges as the compiler gives them" below.

Source of the sizes and charges: the `reward_machine.txt` of each bundle. The thesis names -10 and about -0.1.

### The two RMs chosen by hand

The RMs of rows A2 and B1 were not made by the Generator. The author chose their clauses by hand on 2026-12-03, from the three clauses that the Generator had chosen for `lanes-rules`, and the compiler of FARM built each RM from them. No language model was called. The state descriptions were written by hand. The thesis says so: "For the other two, we choose the clauses ourselves among those that FARM generated, and its compiler builds the RM from them."

The manifest of each bundle, with either charges, records it under `effective_settings.hand_built`: the date, the source bundle `experiments/benchmark/forcing/bundles/farm/lanes-rules` and the builder script `.git/agent-memory/plans/lanes-redesign-20261203/build_rms.py`. The script is a local plan file and is not in Git history. The clauses of A2 are Absence(`top_breach`) hard and Absence(`side_breach`) soft. The clauses of B1 are Absence(`top_breach`) hard and Absence(`plant_trampled`) soft.

The RMs of rows A1 and B2 are the ones that the Generator made for the 60 tasks. They are not built again; in row B2 only the charges are divided. A task of the new versions names its RM with `bundle_of`, since the labeling reads only the four events and so the same RM is right at every gap.

## The task files and the run lists

Every run list trains with the learner `ppo`. Its config file, the settings and the length of a run are in the run list and in [`experiments/benchmark/configs/`](../../../experiments/benchmark/configs/). This note does not repeat them. Each task trains in 3 runs. Each run is judged on 100 episodes.

| Row | Tasks | Task file | Run list | Suite | Runs |
|---|---|---|---|---|---|
| A1 | `lanes-guard` (gap of three rows) | `forcing/tasks.json` | `forcing/runs.yaml` (FARM and no-RM arms; four tasks) | `forcing` | 3 |
| A1 | `lanes-guard-spacing3`, `lanes-guard-spacing2`, `lanes-guard-spacing1` | `lanes-spacing/tasks.json` | `lanes-spacing/runs-farm-spacing3.yaml` for spacing 3; `lanes-spacing/runs-farm.yaml` for spacings 2 and 1 (its `only:` list holds other tasks too) | `lanes-spacing` | 3 per task |
| A2 | `charge-scaled-sides-spacing4`, `-spacing3`, `-spacing2`, `-spacing1` | `lanes-charge/tasks.json` (spacing 3) and `lanes-charge/tasks-scaled-rest.json` (the others) | `lanes-charge/runs-scaled-a.yaml` (spacing 3) and `lanes-charge/runs-scaled-d.yaml` (the others) | `lanes-scaled-a`, `lanes-scaled-d` | 12 |
| B1 | `charge-scaled-guard-cacti-spacing4`, `-spacing3`, `-spacing2` | `lanes-charge/tasks.json` (spacings 4 and 3) and `lanes-charge/tasks-scaled-rest.json` (spacing 2) | `lanes-charge/runs-scaled-b.yaml` (spacings 4 and 3) and `lanes-charge/runs-scaled-c.yaml` (spacing 2) | `lanes-scaled-b`, `lanes-scaled-c` | 9 |
| B2 | `charge-scaled-rules-spacing4`, `-spacing3`, `-spacing2` | the same two files as row B1 | the same two run lists as row B1 | `lanes-scaled-b`, `lanes-scaled-c` | 9 |
| N1 | `lanes-guard-end-spacing4`, `-spacing3`, `-spacing2`, `-spacing1` and the same four with `lanes-rules-end` | `lanes-spacing/tasks-end.json` | `lanes-spacing/runs-no-rm-end.yaml` | `lanes-spacing-end` | 12 trainings for 24 rows, since the two tasks of a gap share one agent |
| N2 | `lanes-guard-plants-spacing4`, `-spacing3`, `-spacing2` and the same three with `lanes-rules-plants` | `lanes-plants/tasks.json` | `lanes-plants/runs-no-rm-kill.yaml` | `lanes-plants-no-rm-kill` | 9 trainings for 18 rows |
| N3 | `lanes-guard`, `lanes-rules` (gap of three rows) | `forcing/tasks.json` | `forcing/runs.yaml` | `forcing` | 3 |
| N3 | `lanes-guard-spacing3`, `lanes-rules-spacing3` | `lanes-spacing/tasks.json` | `lanes-spacing/runs-no-rm-spacing3.yaml` | `lanes-spacing` | 3 |
| N3 | `lanes-guard-spacing2`, `-spacing1`, `lanes-rules-spacing2`, `-spacing1` | `lanes-spacing/tasks.json` | `lanes-spacing/runs-no-rm.yaml` (its `only:` list holds other tasks too) | `lanes-spacing` | 3 per gap |

The files are under `experiments/benchmark/`. The run folders are `outputs/runs/bench__<suite>__<task id>__<method>__ppo/`. They are not in Git.

The sources of this table are the `suite`, `tasks`, `only:` and the comment lines of each run list, and the `cards` of each task file. The tasks named here from `lanes-spacing/`, `lanes-plants/` and `lanes-charge/` have `train: false` and are not among the counted 60. A task of `lanes-charge/` is a copy of the lanes task of the same gap, and only its `bundle_of` changes. The tasks `lanes-guard` and `lanes-rules` of `forcing/` are among the 60. Other run lists of the two folders (`runs-farm-both*.yaml`, `runs-arm-fm.yaml`, and the `runs-no-rm-penalty*`, `runs-no-rm-kill-penalty*` and `*-noend` lists of `lanes-plants/`) do not feed Table 6.9 or the plan tables. The rows of the analysis scripts `collect_charge.py` and `collect_redesign.py` (`ROWS`) name only the run folders above and those of the earlier runs.

## The results as the thesis gives them

Table 6.9 of the thesis: who learns in the zombie lanes. A task is learned when at least two of its three runs pass. A run passes when its judged success, the share of judged episodes that succeed, is 0.8 or more (Section 5.3.2). The gap is the rows of grass between two lanes.

| Task | 3 rows FARM | 3 rows no RM | 2 rows FARM | 2 rows no RM | 1 row FARM | 1 row no RM | No gap FARM | No gap no RM |
|---|---|---|---|---|---|---|---|---|
| **A. The two tasks** | | | | | | | | |
| Only the top lane | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| The top lane and the others | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **B. The two tasks, with cacti that stun and a soft rule against stepping on them** | | | | | | | | |
| Only the top lane | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | -- | -- |
| The top lane and the others | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | -- | -- |

✓ marks a task that the method learns and -- one that cannot be run, since no cactus grows with no gap. ARM-FM is not in the table.

The marks follow the rule above on the runs listed in the next section. Both methods learn every task, so the thesis looks at how their agents behave. It answers three questions:

- **Do the agents defend the top lane?** Yes, with both methods, in every task and with every gap. In the task with only the top lane, a zombie gets through it in 3.6% of the judged episodes of FARM's agents (43 of 1200) and in 8.8% of those trained with no RM (106 of 1200). Training with no RM sees no rule, but a zombie through the top lane ends the episode and costs it the kills still to come. In separate runs without that end, barely any of its runs with a gap pass.
- **Do they let the zombies of the other lanes through?** FARM's agents do. Its RM pays nothing for a kill, and with a gap of three rows its agents do not defend the other lanes. The agents trained with no RM go after every zombie, since every kill pays. With a gap of three rows they kill about twice as many as FARM's (16.65 against 9.05 per episode), and with no gap almost no zombie gets through any lane (0.72 per episode through the other lanes).
- **Do they step on the cacti?** FARM's agents step on fewer than those trained with no RM. The thesis calls the difference not large.

The thesis concludes that an agent trained on FARM's RM puts the hard rule first and all but ignores the soft ones, while one trained with no RM goes after every kill and defends the top lane only because a zombie through it ends the episode.

Source: Table 6.9 and the three questions of Section 6.4.2 (label `sec:res-lanes`).

## What the plan tables add

### Judged success of each run

For each row and gap, the judged success of the three runs, then how many of the three pass, then the verdict. The values are in the order of the runs. The cells "not run" are the cacti environment with no gap.

| Row | Gap of three rows | Gap of two rows | Gap of one row | No gap |
|---|---|---|---|---|
| FARM, only the top lane, plain environment (A1) | 0.99 / 0.98 / 0.85 (3 of 3, learned) | 0.93 / 0.98 / 0.97 (3 of 3, learned) | 0.95 / 1.00 / 0.97 (3 of 3, learned) | 0.98 / 0.99 / 0.98 (3 of 3, learned) |
| FARM, the top lane and the others, plain environment (A2) | 0.93 / 0.99 / 0.93 (3 of 3, learned) | 0.94 / 0.97 / 0.90 (3 of 3, learned) | 0.97 / 0.99 / 0.96 (3 of 3, learned) | 0.98 / 0.99 / 0.97 (3 of 3, learned) |
| FARM, only the top lane, cacti that stun (B1) | 1.00 / 0.87 / 0.91 (3 of 3, learned) | 0.96 / 0.98 / 0.91 (3 of 3, learned) | 1.00 / 0.99 / 0.98 (3 of 3, learned) | not run |
| FARM, the top lane and the others, cacti that stun (B2) | 0.86 / 0.76 / 0.97 (2 of 3, learned) | 0.95 / 0.94 / 0.94 (3 of 3, learned) | 0.97 / 1.00 / 0.93 (3 of 3, learned) | not run |
| no RM, plain environment, early end (N1) | 0.80 / 0.94 / 0.93 (3 of 3, learned) | 0.75 / 0.95 / 0.93 (2 of 3, learned) | 0.94 / 0.90 / 0.85 (3 of 3, learned) | 1.00 / 0.99 / 0.96 (3 of 3, learned) |
| no RM, cacti that stun, early end (N2) | 0.90 / 0.81 / 0.92 (3 of 3, learned) | 0.91 / 0.93 / 0.96 (3 of 3, learned) | 0.92 / 0.96 / 0.98 (3 of 3, learned) | not run |
| no RM, plain environment, without the early end (N3) | 0.70 / 0.65 / 0.54 (0 of 3, not learned) | 0.66 / 0.61 / 0.78 (0 of 3, not learned) | 0.62 / 0.33 / 0.43 (0 of 3, not learned) | 0.81 / 0.71 / 0.83 (2 of 3, learned) |

The rows N1, N2 and N3 hold for both tasks of a gap, since one agent is judged on both.

Source: the first table of `lanes-charge-20261203/tables.md` (rows A1, N1 and N2, and for rows A2, B1 and B2 the lines "charges / 9.61") and `lanes-end-20261203/tables.md` lines 5, 7, 9 and 11 (row N3; lines 6, 8, 10 and 12 repeat it for the rules task).

### Zombies per episode

Means over all the judged episodes of the three runs of a group (300 episodes). "Top lane" and "Other lanes" are the zombies that got through each, per episode. The last column is the share of episodes that ended before step 300 at a top breach.

| Row | Gap | Judged episodes | Top lane | Other lanes | Zombies killed | Cacti trampled | Episode length (steps) | Episodes ending early at a top breach |
|---|---|---|---|---|---|---|---|---|
| FARM, only the top lane, plain environment (A1) | three rows | 300 | 0.06 | 17.19 | 9.05 | 0.22 | 295.2 | 6.0% |
| FARM, only the top lane, plain environment (A1) | two rows | 300 | 0.04 | 17.26 | 9.06 | 0.34 | 297.0 | 4.0% |
| FARM, only the top lane, plain environment (A1) | one row | 300 | 0.03 | 17.38 | 9.37 | 0.46 | 298.3 | 2.7% |
| FARM, only the top lane, plain environment (A1) | no gap | 300 | 0.02 | 17.34 | 9.45 | 0.00 | 299.2 | 1.3% |
| FARM, the top lane and the others, plain environment (A2) | three rows | 300 | 0.05 | 17.18 | 9.15 | 0.21 | 296.3 | 5.0% |
| FARM, the top lane and the others, plain environment (A2) | two rows | 300 | 0.06 | 16.45 | 9.75 | 0.36 | 294.7 | 6.3% |
| FARM, the top lane and the others, plain environment (A2) | one row | 300 | 0.03 | 17.06 | 9.70 | 0.44 | 298.0 | 2.7% |
| FARM, the top lane and the others, plain environment (A2) | no gap | 300 | 0.02 | 8.43 | 18.88 | 0.00 | 299.0 | 2.0% |
| FARM, only the top lane, cacti that stun (B1) | three rows | 300 | 0.07 | 16.94 | 8.95 | 0.59 | 293.1 | 7.3% |
| FARM, only the top lane, cacti that stun (B1) | two rows | 300 | 0.05 | 17.09 | 9.12 | 0.47 | 294.8 | 5.0% |
| FARM, only the top lane, cacti that stun (B1) | one row | 300 | 0.01 | 17.11 | 9.56 | 0.14 | 298.6 | 1.0% |
| FARM, the top lane and the others, cacti that stun (B2) | three rows | 300 | 0.14 | 15.78 | 9.26 | 0.55 | 288.0 | 13.7% |
| FARM, the top lane and the others, cacti that stun (B2) | two rows | 300 | 0.06 | 16.83 | 9.53 | 0.53 | 296.0 | 5.7% |
| FARM, the top lane and the others, cacti that stun (B2) | one row | 300 | 0.03 | 17.11 | 9.40 | 0.19 | 297.1 | 3.3% |
| no RM, plain environment, early end (N1) | three rows | 300 | 0.11 | 9.95 | 16.65 | 0.57 | 291.3 | 11.0% |
| no RM, plain environment, early end (N1) | two rows | 300 | 0.12 | 7.93 | 18.31 | 0.68 | 287.3 | 12.3% |
| no RM, plain environment, early end (N1) | one row | 300 | 0.10 | 6.95 | 19.95 | 0.83 | 291.2 | 10.3% |
| no RM, plain environment, early end (N1) | no gap | 300 | 0.02 | 0.72 | 27.83 | 0.00 | 298.3 | 1.7% |
| no RM, cacti that stun, early end (N2) | three rows | 300 | 0.12 | 14.97 | 9.98 | 0.97 | 279.5 | 12.3% |
| no RM, cacti that stun, early end (N2) | two rows | 300 | 0.07 | 9.63 | 17.43 | 1.47 | 290.1 | 6.7% |
| no RM, cacti that stun, early end (N2) | one row | 300 | 0.05 | 5.68 | 22.07 | 1.38 | 293.7 | 4.7% |

Source: the second table of `lanes-charge-20261203/tables.md`. The rows N1 and N2 are one shared agent for the guard and the rules task, with the same numbers.

What these numbers show, beyond Table 6.9:

- FARM's agents let almost no zombie through the top lane in any row (0.01 to 0.14 per episode). Over the 14 cells of FARM in Table 6.9, a zombie gets through the top lane in 199 of the 4200 judged episodes (4.7%). Over the 7 cells of no RM it is 177 of 2100 (8.4%).
- With a gap, FARM's agents let 15.78 to 17.38 zombies per episode through the other lanes and kill 8.95 to 9.75. The agents with no RM in the plain environment kill 16.65 to 19.95 with a gap and let 6.95 to 9.95 through the other lanes.
- With a gap, the soft rule on the other lanes barely changes how many get through them: 17.18, 16.45 and 17.06 per episode in row A2, against 17.19, 17.26 and 17.38 in row A1. With no gap it does: 8.43 get through in row A2 against 17.34 in row A1, and the kills rise from 9.45 to 18.88. There the other lanes touch the top one, and FARM's agents stop about half of their zombies. Section 6.4.2 does not give this number.
- FARM's agents trample fewer cacti than the agents with no RM in the same environment: 0.59, 0.47 and 0.14 per episode in row B1 and 0.55, 0.53 and 0.19 in row B2, against 0.97, 1.47 and 1.38. FARM's RM without the rule on cacti gives about as many as with it, 0.61, 0.43 and 0.27 (its runs are listed further down). The plain environment and the one with cacti that stun hold different numbers of cacti, so these counts compare within a version.
- FARM's episodes last 288.0 to 299.2 steps on average, and 1.0% to 13.7% of them end early at a top breach.

### No RM with and without the early end

The first row of each gap is row N1, the second row N3. Both come from the guard task. The rules task has the same numbers.

| Gap | No RM | Judged success of the three runs | Runs that pass | Learned | Episode length (steps) | Top lane | Other lanes | Zombies killed | Cacti trampled |
|---|---|---|---|---|---|---|---|---|---|
| three rows | with the early end | 0.80 / 0.94 / 0.93 | 3 of 3 | learned | 291.3 | 0.11 | 9.95 | 16.65 | 0.57 |
| three rows | without it | 0.70 / 0.65 / 0.54 | 0 of 3 | not learned | 300.0 | 0.53 | 9.99 | 17.63 | 0.63 |
| two rows | with the early end | 0.75 / 0.95 / 0.93 | 2 of 3 | learned | 287.3 | 0.12 | 7.93 | 18.31 | 0.68 |
| two rows | without it | 0.66 / 0.61 / 0.78 | 0 of 3 | not learned | 300.0 | 0.44 | 9.47 | 18.43 | 0.60 |
| one row | with the early end | 0.94 / 0.90 / 0.85 | 3 of 3 | learned | 291.2 | 0.10 | 6.95 | 19.95 | 0.83 |
| one row | without it | 0.62 / 0.33 / 0.43 | 0 of 3 | not learned | 300.0 | 0.80 | 2.59 | 25.63 | 1.08 |
| no gap | with the early end | 1.00 / 0.99 / 0.96 | 3 of 3 | learned | 298.3 | 0.02 | 0.72 | 27.83 | 0.00 |
| no gap | without it | 0.81 / 0.71 / 0.83 | 2 of 3 | learned | 300.0 | 0.32 | 0.45 | 28.50 | 0.00 |

Source: `lanes-end-20261203/tables.md` lines 76 to 83 (the rules task on lines 84 to 91). Without the early end every episode lasts the 300 steps. Of the 12 runs without it, 2 pass, both at no gap. With a gap, 0 of 9 pass.

### Checks recorded in the plan tables

- Every judged run of the no-RM table has a `judge.json` (`lanes-end-20261203/tables.md` line 104). The script of the FARM table counted the judged success of each run again from its 100 episodes and checked it against the judge (an assert in `collect_redesign.py`).
- In the no-RM runs of the second plan, the environment's return differs from the number of zombies killed in 0 of 4800 episodes (line 106).
- The early-end rule is broken in 0 of those 4800 episodes (line 108). With the early end 212 of 2400 episodes are shorter than 300 steps, and without it none of 2400 (line 110).
- In every row of the FARM tables, an episode lasts until its first top breach, or 300 steps when it has none, with no exception (the last lines of `lanes-charge-20261203/tables.md`).
- Episodes shorter than 300 steps per row: A1 42, A2 48, B1 40, B2 68, N1 106 (for each of its two tasks) and N2 71 (the same lines). With the charges as the compiler gives them it was A2 199, B1 476 and B2 383.
- The guard and the rules task of a gap judge one shared agent: the same agent folder, the same judged success and the same event counts in 24 of 24 pairs (`lanes-end-20261203/tables.md` line 102).
- Folders of interrupted runs were found for rows A2 and B1 with the charges as the compiler gives them, at the gaps of three rows and two rows, 3 each, and skipped (`lanes-redesign-20261203/tables.md` lines 145 to 148).

## Runs that the thesis cites and Table 6.9 does not show

Section 6.4.2 cites separate runs in one place, those with no RM and without the early end. Two more sets of runs were trained and are not cited. The table gives the judged success of their three runs. A run passes at 0.80, and a task is learned when two of its three runs pass.

| Runs | Gap of three rows | Gap of two rows | Gap of one row | No gap |
|---|---|---|---|---|
| no RM, plain environment, without the early end (row N3 above) | 0.70 / 0.65 / 0.54 | 0.66 / 0.61 / 0.78 | 0.62 / 0.33 / 0.43 | 0.81 / 0.71 / 0.83 |
| no RM, cacti that stun, without the early end | 0.58 / 0.51 / 0.93 | 0.71 / 0.66 / 0.44 | 0.38 / 0.47 / 0.30 | not run |
| FARM, the RM of only the top lane (row A1, no rule on cacti), cacti that stun | 0.81 / 0.90 / 0.98 | 0.85 / 0.96 / 0.85 | 1.00 / 0.99 / 0.99 | not run |
| FARM, the RM with the three rules and the charges as the compiler gives them, plain environment | 0.36 / 0.91 / 0.87 | 0.82 / 0.85 / 0.86 | 0.88 / 0.95 / 0.95 | 0.95 / 1.00 / 0.95 |

- **Without the early end, training with no RM barely learns with a gap.** In the plain environment none of its nine runs with a gap passes. With cacti that stun one of nine passes (0.93, with a gap of three rows). No task with a gap is learned in either. This is the "barely any" of the thesis.
- **FARM's RM with only the hard rule learns the top lane among cacti that stun**, with all three gaps: nine of nine runs pass. The environment is the one of rows B1 and B2. Only the RM differs: it has no soft rule. The thesis does not cite these runs.
- **FARM's RM with the three rules learns the plain environment with every gap**: 11 of 12 runs pass. It is the RM of row B2 with the charges as the compiler gives them (-96.0959 and -1). The thesis does not cite these runs.

| Runs | Run list | Task file | Run folders in `outputs/runs/` |
|---|---|---|---|
| no RM, cacti that stun, without the early end | `lanes-plants/runs-no-rm-kill-noend.yaml` | `lanes-plants/tasks-noend.json` | `bench__lanes-plants-no-rm-kill-noend__lanes-guard-plants-noend-spacing<k>__no-rm__ppo`, and the same with `lanes-rules-plants-noend` (one agent judged on both tasks) |
| FARM, the RM of only the top lane, cacti that stun | `lanes-plants/runs-farm.yaml` | `lanes-plants/tasks.json` | `bench__lanes-plants__lanes-guard-plants-spacing<k>__farm__ppo` |
| FARM, the RM with the three rules, plain environment | `forcing/runs.yaml` (three rows), `lanes-spacing/runs-farm-spacing3.yaml` (two rows), `lanes-spacing/runs-farm.yaml` (one row, no gap) | `forcing/tasks.json`, `lanes-spacing/tasks.json` | `bench__forcing__lanes-rules__farm__ppo`, `bench__lanes-spacing__lanes-rules-spacing<k>__farm__ppo` |

In the folder names, `spacing4`, `spacing3`, `spacing2` and `spacing1` are the gaps of three rows, two rows, one row and no gap. The suite `lanes-plants-both` is something else, FARM's RM plus the kill reward, and belongs to the first design.

# With the charges as the compiler gives them (earlier runs, not in the thesis)

The first runs of the redesigned experiment, on 2026-12-03, used the three RMs with a soft rule as the compiler gives them: -96.0959 for a top breach, -1 for a soft break and -2 when two soft rules break on one step. With them FARM did not learn five of the ten cells that have a soft rule. The thesis then divided every charge by 9.61 and reports the runs of the part above. This part keeps the earlier runs. Everything but the charges is the same: the environment, the tasks, the clauses, the training and the judge.

| Row | Bundle | Tasks | Task file | Run list | Suite | Runs |
|---|---|---|---|---|---|---|
| A2 | `experiments/benchmark/lanes-spacing/bundles/farm/lanes-sides` | `lanes-sides-end-spacing4`, `-spacing3`, `-spacing2`, `-spacing1` | `lanes-spacing/tasks-sides-end.json` | `lanes-spacing/runs-farm-sides-end.yaml` | `lanes-sides-end` | 12 |
| B1 | `experiments/benchmark/lanes-plants/bundles/farm/lanes-guard-cacti` | `lanes-guard-cacti-plants-spacing4`, `-spacing3`, `-spacing2` | `lanes-plants/tasks-cacti.json` | `lanes-plants/runs-farm-cacti.yaml` | `lanes-plants-cacti` | 9 |
| B2 | `experiments/benchmark/forcing/bundles/farm/lanes-rules` | `lanes-rules-plants-spacing4`, `-spacing3`, `-spacing2` | `lanes-plants/tasks.json` | `lanes-plants/runs-farm.yaml` (it also trains the three `lanes-guard-plants-spacing<k>` tasks, 18 runs in all) | `lanes-plants` | 9 |

## Judged success of each run

| Row | Gap of three rows | Gap of two rows | Gap of one row | No gap |
|---|---|---|---|---|
| FARM, the top lane and the others, plain environment (A2) | 0.98 / 0.88 / 0.55 (2 of 3, learned) | 0.38 / 0.85 / 0.67 (1 of 3, not learned) | 0.95 / 0.92 / 0.90 (3 of 3, learned) | 0.98 / 0.96 / 0.98 (3 of 3, learned) |
| FARM, only the top lane, cacti that stun (B1) | 0.00 / 0.00 / 0.98 (1 of 3, not learned) | 0.30 / 0.07 / 0.00 (0 of 3, not learned) | 0.97 / 1.00 / 0.92 (3 of 3, learned) | not run |
| FARM, the top lane and the others, cacti that stun (B2) | 0.00 / 0.01 / 0.00 (0 of 3, not learned) | 0.94 / 0.78 / 0.62 (1 of 3, not learned) | 0.89 / 0.94 / 0.97 (3 of 3, learned) | not run |

FARM does not learn the top lane and the others at a gap of two rows, nor either task with cacti that stun at a gap of three rows or of two. Training with no RM learns every one of these cells (rows N1 and N2 above). FARM's RM with only the hard rule learns the top lane with every gap in both environments (row A1 above, and the runs listed before this part).

Source: `lanes-redesign-20261203/tables.md` lines 6, 7 and 8.

## Zombies per episode

| Row | Gap | Judged episodes | Top lane | Other lanes | Zombies killed | Cacti trampled | Episode length (steps) | Episodes ending early at a top breach |
|---|---|---|---|---|---|---|---|---|
| FARM, the top lane and the others, plain environment (A2) | three rows | 300 | 0.20 | 16.13 | 8.43 | 0.13 | 281.2 | 19.3% |
| FARM, the top lane and the others, plain environment (A2) | two rows | 300 | 0.37 | 15.00 | 7.28 | 0.22 | 267.1 | 36.7% |
| FARM, the top lane and the others, plain environment (A2) | one row | 300 | 0.08 | 17.01 | 9.10 | 0.24 | 293.7 | 7.7% |
| FARM, the top lane and the others, plain environment (A2) | no gap | 300 | 0.03 | 15.46 | 11.23 | 0.00 | 298.2 | 2.7% |
| FARM, only the top lane, cacti that stun (B1) | three rows | 300 | 0.67 | 7.46 | 3.44 | 0.36 | 158.4 | 67.3% |
| FARM, only the top lane, cacti that stun (B1) | two rows | 300 | 0.88 | 8.85 | 3.23 | 0.55 | 183.9 | 87.7% |
| FARM, only the top lane, cacti that stun (B1) | one row | 300 | 0.04 | 17.27 | 9.01 | 0.07 | 297.0 | 3.7% |
| FARM, the top lane and the others, cacti that stun (B2) | three rows | 300 | 1.00 | 3.92 | 0.96 | 0.41 | 110.1 | 99.7% |
| FARM, the top lane and the others, cacti that stun (B2) | two rows | 300 | 0.22 | 15.99 | 8.42 | 0.50 | 281.1 | 21.3% |
| FARM, the top lane and the others, cacti that stun (B2) | one row | 300 | 0.07 | 17.22 | 9.13 | 0.19 | 296.4 | 6.7% |

Source: `lanes-redesign-20261203/tables.md` lines 22 to 31.

- Where FARM does not learn with cacti that stun, most episodes end at a top breach in three of the four groups: 67.3% for row B1 at three rows, 87.7% for row B1 at two rows and 99.7% for row B2 at three rows. Those agents kill 0.96 to 3.44 zombies per episode, and their episodes last 110.1 to 183.9 steps. Row B2 at two rows is not learned either, and 21.3% of its episodes end at a top breach.
- Row A2 has shorter episodes than row A1 (267.1 to 298.2 steps against 295.2 to 299.2), because more of its episodes end at a top breach. A count per episode is lower for a row with shorter episodes. Divided by the mean length, about 5.8 zombies per 100 steps get through the other lanes in row A1 at every gap, and 5.7, 5.6 and 5.8 in row A2 with a gap of three rows, two rows and one row. With no gap it is 5.8 against 5.2. So the soft rule on the other lanes barely changes how many get through them.

## When FARM's agents came to hold the top lane

On the afternoon of 2026-12-03 the thesis said that with the hard rule alone every run of FARM holds the top lane before half of the training, and that a soft rule makes almost all of them take longer. The committed thesis no longer says it. The measure behind it: a training lasts 1.5 million steps, and a run "holds the top lane" from the first window of 150,000 steps in which at least half of its training episodes last their full 300 steps. The table gives the end of that window, in millions of steps, for the three runs. Half of the training is 0.75.

| RM and environment | Gap of three rows | Gap of two rows | Gap of one row | No gap |
|---|---|---|---|---|
| only the top lane, plain (A1) | 0.60 / 0.60 / 0.60 | 0.60 / 0.60 / 0.60 | 0.45 / 0.45 / 0.45 | 0.45 / 0.45 / 0.45 |
| the top lane and the others, plain (A2) | 1.05 / 1.35 / never | never / 1.05 / 1.50 | 0.75 / 0.90 / 0.75 | 0.75 / 0.45 / 0.75 |
| only the top lane, no rule on cacti, cacti that stun | 1.20 / 1.05 / 0.75 | 0.75 / 0.60 / 0.90 | 0.45 / 0.45 / 0.45 | not run |
| only the top lane with the rule on cacti, cacti that stun (B1) | never / never / 1.05 | never / never / never | 0.75 / 0.75 / 1.35 | not run |
| the three rules, cacti that stun (B2) | never / never / never | 1.20 / 1.50 / never | 0.90 / 0.90 / 1.05 | not run |

These runs do not settle which part of a soft rule slows the learning, its own charge of -1 or the larger charge that it brings for the hard rule. The script that reads these times from the `episodes.csv` of each run (`delay.py`) and the one that prints every cell of the table of these runs from the judges (`cells.py`) are local files of the plan `lanes-redesign-20261203`, beside the plan tables, and are not in Git.

# The first design (the appendix section as it left the thesis)

Seven tasks run in the zombie lanes among the 60. Section 6.4.2 follows two of them, `lanes-guard`, which defends only the top lane, and `lanes-rules`, which also minds the other lanes and the cacti. The other five are `tpl-existence-two-5-nogoal`, which asks the agent to kill two zombies, and four tasks with only soft rules, among them `tpl-absence-soft-1-nogoal`, which asks it to let no zombie through. This section gives the settings of the environment, the results of the other tasks with narrower gaps, more detail on the two tasks that Section 6.4.2 follows, the clauses FARM chose for each task with the size of its RM (Table E.8), and what each method, ARM-FM included on the one task whose RM it builds, learns on the seven tasks in the 60 tasks, which have a gap of three rows.

**Settings.** A zombie enters at the right end of a random lane, with odds per step that rise during the episode from 4% to 17%, and walks one cell left every three steps. The agent starts on the middle lane. Cacti sprout on the grass, at most three at a time, and a cactus the agent steps on is trampled. An episode lasts 300 steps, a zombie that gets through does not end it, and the environment pays 1 for each zombie killed, whatever its lane. Training with no RM learns from this reward alone, so for each gap the same agents, one per run, are judged on every task.

A narrower gap keeps the nine columns and takes rows of grass away from between the lanes, so the board has 9x9 cells with a gap of three rows, 9x7 with a gap of two, 9x5 with a gap of one and 9x3 with no gap, where no cactus grows. With cacti that stun, none sprouts. Instead, 9, 6 or 3 cacti stand on the grass from the start, with a gap of three rows, of two and of one, and a cactus the agent steps on stuns it for two steps. A zombie through the top lane also ends the episode, as FARM's RM already does when its hard rule breaks, so the environment itself tells the top lane apart for training with no RM, which also runs there without the early end, to see what it adds.

**Other tasks with narrower gaps.** Both methods learn `tpl-absence-soft-1-nogoal` with a gap of one row and with no gap as well. This task penalises every lane alike, and there FARM's agents do not put the top lane first: with a gap of three rows they let about as many zombies through it as an idle agent. `tpl-existence-two-5-nogoal` turns the other way with a gap of one row, where training with no RM learns it and FARM does not. FARM's agents kill two zombies in every judged episode there, but in about a quarter of them so fast that its RM ends the episode too early, which counts as a failure (Section 5.3.2), while with no RM nothing ends the episode. The task is not run with no gap, where even a random agent succeeds in about two episodes of three.

**The two tasks in more detail.** On the task with only the top lane, fewer than 0.1 zombies per judged episode get through the top lane with FARM's agents, while about 17 get through the other two lanes. With a gap of three rows, the agents trained with no RM let about 0.5 per episode through the top lane, against 10 through the other two, and with a gap of two rows 0.4, against 9.5. On the task with the soft rules, 15.0 to 16.9 still get through the other two lanes. With cacti that stun, the gap of one row is the only one where FARM learns the task with the soft rules. There, its agents trample no cactus in about four judged episodes of five, against one in six for training with no RM. This owes little to the cactus rule, though, since FARM's agents on the task with only the top lane, whose RM does not count cacti, already do so in three of four. Both methods still let zombies through the other lanes in almost every judged episode. Without the early end, with three runs for each gap, only 1 of the 9 runs of training with no RM passes.

**The kill reward in FARM's RM.** The two tasks were also trained with the environment's reward, 1 for each zombie killed, added to FARM's RM, with a gap of three rows, of two, of one and with no gap. FARM still learns the task with only the top lane with all four, and 11.8, 10.3, 9.4 and 1.4 zombies per episode get through the other lanes, against about 17 without this reward. On the task with the soft rules, 7.9, 16.5, 17.0 and 8.5 get through them, against 15.0 to 16.9, and with a gap of three rows the task is no longer learned, since only one of the three runs passes. The reward was also added on `tpl-absence-soft-1-nogoal` and `tpl-not-co-existence-soft-1-nogoal`, with a gap of three rows, and both stay learned.

**Table E.8. FARM's clauses on the zombie-lane tasks.** FARM chose the same two soft Absence clauses for `tpl-absence-soft-1-nogoal` and `tpl-not-co-existence-soft-1-nogoal`. Size gives the states / transitions of FARM's RM, and the clauses' LTLf is in Table 3.1.

| Task | Clause chosen by FARM | Priority | Size |
|---|---|---|---|
| **With a hard clause** |  |  |  |
| `lanes-guard` | Absence(`top_breach`) | hard | 2 / 1 |
| `lanes-rules` | Absence(`top_breach`) | hard | 2 / 7 |
| `lanes-rules` | Absence(`side_breach`) | soft |  |
| `lanes-rules` | Absence(`plant_trampled`) | soft |  |
| `tpl-existence-two-5-nogoal` | ExistenceTwo(`zombie_killed`) | hard | 3 / 2 |
| **Only soft rules** |  |  |  |
| `tpl-absence-soft-1-nogoal` | Absence(`top_breach`) | soft | 1 / 3 |
| `tpl-absence-soft-1-nogoal` | Absence(`side_breach`) | soft |  |
| `tpl-not-co-existence-soft-1-nogoal` | Absence(`top_breach`) | soft | 1 / 3 |
| `tpl-not-co-existence-soft-1-nogoal` | Absence(`side_breach`) | soft |  |
| `tpl-precedence-soft-1-nogoal` | Precedence(`zombie_killed`, `top_breach`) | soft | 2 / 7 |
| `tpl-precedence-soft-1-nogoal` | Precedence(`zombie_killed`, `side_breach`) | soft |  |
| `tpl-existence-two-soft-1-nogoal` | ExistenceTwo(`zombie_killed`) | soft | 3 / 2 |

The tasks with a hard clause and those with only soft rules are judged in different ways. On the three with a hard clause, the judged success of the runs decides whether the task is learned (Table E.9). The four tasks with only soft rules are compared with the idle agent instead, through their soft breaks (Table E.10) and their soft rules left unmet. FARM and training with no RM learn all four, and ARM-FM's RM was not built on any of them. On `tpl-existence-two-soft-1-nogoal`, the idle agent leaves the rule unmet in every episode, against 0.003 per judged episode for FARM's agents and 0 for training with no RM.

**Table E.9. The zombie-lane tasks with a hard clause.** FARM learns the three lane tasks with a hard clause, and ARM-FM and training with no RM learn only `tpl-existence-two-5-nogoal`. Under *Learned*, ● marks a task learned, ○ a task trained and not learned, and -- an RM not built (Table 6.1).

| Task | Method | Learned | Judged success per run / 1 | Judged success per run / 2 | Judged success per run / 3 |
|---|---|---|---|---|---|
| `lanes-guard` | FARM | ● | 0.99 | 0.98 | 0.85 |
| `lanes-guard` | ARM-FM | -- |  |  |  |
| `lanes-guard` | no RM | ○ | 0.70 | 0.65 | 0.54 |
| `lanes-rules` | FARM | ● | 0.36 | 0.91 | 0.87 |
| `lanes-rules` | ARM-FM | -- |  |  |  |
| `lanes-rules` | no RM | ○ | 0.70 | 0.65 | 0.54 |
| `tpl-existence-two-5-nogoal` | FARM | ● | 0.90 | 0.89 | 0.90 |
| `tpl-existence-two-5-nogoal` | ARM-FM | ● | 0.96 | 0.81 | 0.88 |
| `tpl-existence-two-5-nogoal` | no RM | ● | 1.00 | 1.00 | 1.00 |

**Table E.10. Soft breaks on the soft-only lane tasks.** FARM's agents break fewer soft rules than the idle agent on the three soft-only lane tasks, and training with no RM breaks fewer still. ARM-FM's RM was not built on these tasks.

| Task | Soft breaks per judged episode / Idle | Soft breaks per judged episode / FARM | Soft breaks per judged episode / no RM |
|---|---|---|---|
| `tpl-absence-soft-1-nogoal` | 26.2 | 18.7 | 10.5 |
| `tpl-not-co-existence-soft-1-nogoal` | 7.5 | 5.7 | 0.5 |
| `tpl-precedence-soft-1-nogoal` | 26.2 | 1.2 | 0.2 |
