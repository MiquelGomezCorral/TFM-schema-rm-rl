# Scripts of the benchmark

Every command runs from the repository root, inside the `RM_RL_env` Conda environment, with `PYTHONPATH=app`. The shell scripts set `PYTHONPATH` themselves. The full recipe, with the order of the steps, is [`../REPRODUCE.md`](../REPRODUCE.md).

## The three drivers

- `generate.sh`: builds the bundles. It runs the closed set, then every group for both methods, then `ablate-rm` for the ablation tasks. `--dry-run` lists the commands and `--suite smoke` runs the small test of [`../smoke/`](../smoke/).
- `train.sh <group>`: trains one group from its `runs.yaml`, for example `train.sh pilot`. It passes the other flags to `run-suite`.
- `evaluate.sh <group>`: judges every finished run of a group that has no judgement yet, then aggregates the group into `outputs/results/<group>/`.

## Builders (no model call)

- `build_ablation.py`: builds the ablation bundles from the FARM bundles ([`../ablation/`](../ablation/)).
- `build_forcing_bundles.py`: compiles the right-answer RMs of the forcing group into `../forcing/reference/`.
- `build_xland_reference.py`: compiles the right-answer RMs of the `xland` group.
- `render_xland.py`: writes the XLand rulesets, environment pages and task texts, since the ARM-FM paper does not print them.

## Live checks of the environments

Each plays the environment with scripted policies and checks its schedule, determinism and observation.

- `check_service_room.py` and `check_service_room_carry.py`: the service room and its carrying start, used by the box-carry group.
- `check_forcing.py`: the zombie lanes and `KeyGift`.
- `check_forced_starts.py`: the forced starts of the key levels.
- `check_shop.py`: the shop levels.

## Checks and analysis of RMs and runs

- `check_too_simple.py`: finds the generated RMs that end every episode at once. Read-only.
- `cycles.py`: finds the rewarding loops of ARM-FM RMs, that is, cycles whose rewards add to more than zero. Read-only.
- `ready_list.py`: lists the bundles that are complete and can train now. Read-only.
- `judge_runs.py`: lists the judge state of every run folder and, on request, judges the stale ones again.
- `results_table.py`: one table of every training run under a runs root. Read-only on the runs.

## `cluster/`

Trains runs on the university cluster through SLURM and brings the finished run folders back into `outputs/runs/`. `cluster_runs.py` is the tool, `job.sh` and `setup.sh` run on the cluster, and `cluster/README.md` explains how to use them.
