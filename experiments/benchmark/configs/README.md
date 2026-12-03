# Learner settings

Each file is the setting of one learner. A run list names it under `learners:` and picks one with `learner:`. `run-suite` adds the task, the method and the run on top. This folder is the one place for the training settings, so look here for their values. This note does not repeat them.

The comments at the top of each file say where its values come from.

| File | Run lists that name it |
|---|---|
| `ppo.yaml` | Those of base, templates, complex, box-carry, forcing, forced start, pilot, ablation, `armfm-paper`, `xland`, `lanes-plants`, `lanes-spacing` and `../tuning/`. In `../shop/`: `runs-level1.yaml`, `runs-level1-shop-reward.yaml`, `runs-levels2-5-shop-reward.yaml`, `runs-no-rm.yaml`, `runs-pot.yaml` and `runs-size-no-rm.yaml`. The thesis table of PPO values (Table C.1, in [`docs/paper/thesis-appendix/models-and-settings.md`](../../../docs/paper/thesis-appendix/models-and-settings.md)) is this file. In the tuning it is the setting called s07 ([`../tuning/`](../tuning/)). |
| `ppo-shop.yaml` | 16 run lists of [`../shop/`](../shop/): `runs-levels2-5.yaml`, `runs-size-farm.yaml`, `runs-grow.yaml`, `runs-two-farm.yaml`, `runs-two-no-rm.yaml`, `runs-task-curriculum-farm.yaml`, `runs-task-curriculum-no-rm.yaml`, `runs-curriculum-shop.yaml` and the grid lists `runs-grid-s1*.yaml` and `runs-grid-s23*.yaml`. |
| `ppo-onehot.yaml` | Two shop side tests: `runs-size-farm-std.yaml` and `runs-curriculum.yaml`. |
| `dqn.yaml` | The learner pilot ([`../pilot/`](../pilot/)), the speed check ([`../tuning/ppo/speed/`](../tuning/ppo/speed/)) and a `learners:` entry in most other run lists, which select PPO. |

The `xland` run lists also define variants of PPO inside the run list, such as `ppo-noemb`.
