# Ablation: RMs with one reward part off

This folder holds a small experiment built to show what each reward part of a FARM RM does. It is not used by the thesis as far as the files show: the thesis text of 2026-12-03 reports no ablation of the reward parts.

## What it asks

A FARM RM pays through six parts: progress, the well, soft break, soft pending, end judgment and the recurrent soft penalty. The `ablate-rm` command rebuilds an RM with one part turned off. The run list trains FARM on three tasks with each of the six variants and with the unchanged RM as a control (`none`), to see which part the agent needs in order to learn the task.

## What is here

- `runs.yaml`: the run list. FARM only, 1.5M steps, 3 runs per variant, so 3 tasks x 7 variants x 3 runs = 63 runs. It picks the tasks listed in `../complex/ablation.json`: `lanes-rules`, `cx-goal-one-rule` and `cx-goal-many-rules`. The training settings are the files in `../configs/`.
- `bundles/<task>/off-<variant>/`: the rebuilt RMs, one folder per task and variant, for `cx-goal-many-rules`, `cx-goal-one-rule` and `cx-rules-only`. The control is the task's own FARM RM, so it is not copied here.
- `bundles-r0/cx-goal-many-rules/off-<variant>/`: the same six variants for that one task, kept apart from `bundles/`.

A mismatch to know about: `ablation.json` lists `lanes-rules`, which replaced `cx-rules-only` on 2026-11-19, but `bundles/` still holds `cx-rules-only` and has no `lanes-rules` folder. The `lanes-rules` variants would come from `ablate-rm` on its reference RM in `../forcing/reference/`.

The tasks come from `../complex/tasks.json` and `../forcing/tasks.json`. `../scripts/build_ablation.py` builds the bundles, and `../scripts/generate.sh --suite ablation` runs `ablate-rm` for them.

## Where the evidence is

The entry [`docs/paper/s8-sequence-switch-table/`](../../../docs/paper/s8-sequence-switch-table/) checks, on one DoorKey RM, that each switch changes only its own part of the reward. It trains nothing.

The heavy output of the runs goes to `outputs/runs/`, which Git ignores.
