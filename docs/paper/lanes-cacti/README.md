# Zombie lanes with cacti (`lanes-cacti/`), 2026-12-03

**What it shows.**

- The last lanes version of the thesis ("Cacti that stun"): cacti stand on the grass from the start, a cactus the agent
  steps on stuns it for 2 steps, and a zombie through the top lane ends the episode. Two tasks (only the top lane; the
  top lane and the others, with soft rules), three boards (9×9, 9×7, 9×5), FARM against training with no RM on the
  environment's reward (+1 per zombie killed), 3 runs per task and board, 100 judged episodes per run. These runs had no
  entry here; this one recounts them from `outputs/runs/`.
- Bar (`sec:eval-learned`): a run passes at judged success 0.8 or more, a task is learned when at least 2 of its 3 runs
  pass. Judged success per run (runs 1, 2, 3), in %:
  - FARM, only the top lane (learned on all three boards): 9×9 81.0, 90.0, 98.0; 9×7 85.0, 96.0, 85.0; 9×5 100.0,
    99.0, 99.0.
  - FARM, the top lane and the others (learned on 9×5 only): 9×9 0.0, 1.0, 0.0; 9×7 94.0, 78.0, 62.0 (1 run passes);
    9×5 89.0, 94.0, 97.0.
  - No RM (learned both tasks on all three boards; the same agents are judged on both tasks): 9×9 90.0, 81.0, 92.0; 9×7
    91.0, 93.0, 96.0; 9×5 92.0, 96.0, 98.0.
  - No RM without the early end (learned nowhere): 9×9 58.0, 51.0, 93.0; 9×7 71.0, 66.0, 44.0; 9×5 38.0, 47.0, 30.0. 1 of
    its 9 runs passes.
- So on the task with the soft rules training with no RM does better than FARM (3 boards learned against 1), a result
  against FARM that stays. A 9×9 run of FARM (only the top lane) and one of no RM score 81.0%, one episode above the bar;
  FARM's 9×7 run at 78.0% is 2 episodes below it.
- FARM on the soft rules at 9×9: two runs let a zombie through the top lane in all 100 judged episodes and their episodes
  last 78.8 steps on average (the early end), with 0.02 and 0.12 kills per episode; the third run's 172.7 steps and 2.73
  kills. The entry does not test why.
- Per judged episode on 9×5, mean of the 3 runs: FARM on the soft rules kills 9.13 zombies and lets 17.22 through the side
  lanes, no RM 22.07 and 5.68; a side lane is breached in 100.0% of FARM's episodes and 97.3% of no RM's. No cactus is
  trampled in 81.7% of FARM's episodes on the soft rules, 75.3% on the top lane only, and 16.3% of no RM's.
- Early end for no RM: a top-lane breach in 4.7% of 9×5 judged episodes with it and 61.7% without it.

**Evidence.** `check/lanes_cacti.py collect` recounts 54 runs (FARM, no RM, no RM without the early end; 2 tasks, 3 boards,
3 runs each; 36 trainings, since each no-RM agent is judged on both tasks) from `outputs/runs/bench__lanes-plants__*`,
`bench__lanes-plants-no-rm-kill__*` and `bench__lanes-plants-no-rm-kill-noend__*`. It stops unless every `config.yaml`
has the group's world (lane spacing 4, 3 or 2, fixed cacti, stun of 2 steps, the early end on or off), reward source,
1.5M steps and PPO, and FARM's bundle is the task's counted machine; the 100 judged episodes have reset seeds 2,000,000
to 2,000,099; each trace is as long as the judge says; the event counts from the traces equal the means in the run's
`test.json`; with the early end, every episode with a top-lane breach stops on the step of its only breach. The default
mode recounts the judged successes from the 54 judge copies and sets the thesis's statements beside the figures: block C
of `tab:res-lanes-distance` (all 12 marks), "1 of its 9 runs passes", "about four judged episodes of five / one in six /
three of four" with no cactus trampled, "almost every judged episode" with a side-lane breach, and the cacti numbers and
the early end of the Settings paragraph. All match; no difference from the thesis found.

**Gaps.** 3 runs per task and board; no test of a difference between methods. The no-RM runs are one result, not two:
the same 9 agents per group serve both tasks. FARM and no RM with the early end have episodes that stop at a top-lane
breach, so their per-episode counts cover fewer steps (FARM on the soft rules at 9×9: 110.1 steps on average); no RM
without the early end plays 300. The 9, 6 or 3 cacti and the 2-step stun are the environment's design: the entry checks
the configs and that no episode tramples more cacti than the board holds (most in one episode: 5 on 9×9, 5 on 9×7, 3 on 9×5), not the stun or
the number by replay. Run groups that exist and are not reported (not read here): no RM with a breach penalty
(`lanes-plants-no-rm-penalty`, `lanes-plants-no-rm-kill-penalty` and the `-noend` variant of each), FARM with the kill
reward (`lanes-plants-both`), and three `bench__smoke-lanes-plants-*` smoke runs. No ARM-FM runs for
these tasks. FARM has no run without the early end: its machine ends the episode at the first top-lane breach either way
(`experiments/benchmark/lanes-plants/README.md`).

**Files.** `README.md`, `check/lanes_cacti.py`, `evidence/runs.json` (per-run figures, 32 KB), `evidence/judge/<method>/`
(54 verbatim `judge.json` copies, 4.2 MB; no traces, no checkpoints).

**Rerun** (no training, no model call, from the repository root in `RM_RL_env`): `python -P
docs/paper/lanes-cacti/check/lanes_cacti.py` prints the tables from `evidence/` alone; `python -P
docs/paper/lanes-cacti/check/lanes_cacti.py collect` rebuilds `evidence/` from `outputs/runs/` (1 s).

**Code.** All 36 trainings recorded commit `bfa24c98` (the one that added the shop level grid, the task curriculum and
this lanes world), 2026-11-24, from `experiments/benchmark/lanes-plants/runs-farm.yaml`, `runs-no-rm-kill.yaml` and
`runs-no-rm-kill-noend.yaml`. The world options are `LanesEnv(lane_spacing, fixed_plants, end_on_top_breach,
plant_stun_steps)` in `app/src/arm_fm/forcing_envs.py`; boards 9×9, 9×7, 9×5 are lane spacing 4, 3, 2.
