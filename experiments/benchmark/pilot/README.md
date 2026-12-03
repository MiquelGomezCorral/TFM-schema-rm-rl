# Pilot: two base tasks on one fixed layout

The pilot group holds two tasks, `base-doorkey` and `base-unlock-pickup`. They are the same two tasks as in `../base/`, on one fixed layout of the environment that never changes, so a judged episode is always the same. The thesis counts them as the Pilot group of Table 5.1 (2 tasks). In the training experiment they train again with a smaller budget.

## What is here

- `tasks.json`: the two tasks, their expected clauses and scripted plans.
- `bundles/farm/` and `bundles/arm-fm/`: the RMs built for them, with the plan check, the labeling check, the status and the log of each. `bundles/labeling_check.json` sums up the labeling checks.
- `traces/`: the records of the scripted plans played on the tasks, with `summary.json`.
- `runs.yaml`: the run list. FARM RMs, 2 tasks x 2 learners (DQN and PPO) x 2 runs = 8 runs of 0.5M steps. The settings are the files in `../configs/`.

## Which experiment used it

- The learner pilot: the run list compares the two learners before the other run lists fix one. The entry [`docs/paper/x1-ppo-tune/`](../../../docs/paper/x1-ppo-tune/) tells what it found, and [`../tuning/ppo/`](../tuning/ppo/) holds the tuning that followed.
- The training setting of the group is Table D.2 of the thesis ([`docs/paper/thesis-appendix/evaluation-details.md`](../../../docs/paper/thesis-appendix/evaluation-details.md)).
- The generation of its RMs is counted in [`docs/paper/generation-table/`](../../../docs/paper/generation-table/).

The heavy output of the runs goes to `outputs/runs/`, which Git ignores.
