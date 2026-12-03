# Tuning of the learner

Two folders hold the runs that chose and checked the PPO setting. The setting itself is the file `../configs/ppo.yaml`, which this note does not repeat.

## `ppo/`: the PPO tuning on the two pilot tasks

The tuning of the PPO setting on the two tasks of [`../pilot/`](../pilot/), with FARM RMs and 0.5M steps. Each subfolder is a run list.

- `base/`: the pilot's PPO setting, as the reference.
- `round1/` and `round2/`: the settings tried in two rounds.
- `confirm/`: the best setting on a further run.
- `speed/`: a speed check of DQN and PPO side by side.
- `procedural/`: the best setting on a new layout every episode, with its own `tasks.json`.
- `summarize.py`, `summarize_procedural.py` and `reset_check.py`: tables of the runs, and a check that counts the distinct start layouts a run trains on.

The entry [`docs/paper/x1-ppo-tune/`](../../../docs/paper/x1-ppo-tune/) holds the result and its page. The thesis gives the chosen setting as Table C.1 ([`docs/paper/thesis-appendix/models-and-settings.md`](../../../docs/paper/thesis-appendix/models-and-settings.md)).

## `ppo-diagnostic/`: a diagnostic on UnlockPickup and DoorKey

Runs of the PPO setting with the RM (FARM) and without it (no RM, the environment's reward), and of variants of the setting, mostly with 1.5M steps. The run lists are the subfolders (`main-p1` to `main-p3`, `explore-p1` to `explore-p3`, `s07x-p1` to `s07x-p3`, `doorkey`, `smoke`), and `tasks.json` holds the tasks. `analyze.py` and `build_page.py` summarise the runs, and `episode_facts.py`, `random_agent.py` and `reset_check.py` measure the episodes. `results/` keeps the small outputs, and its `README.md` says how to rerun them.

It is not used by the thesis as far as the files show.

The heavy output of the runs goes to `outputs/runs/`, which Git ignores.
