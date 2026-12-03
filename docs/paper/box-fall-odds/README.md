# Falling box: how often the rule can be met (`box-fall-odds/`), 2026-12-03

**What it shows.** The box-carry rule "whenever the box falls, pick it up on your very next move" can be met only when
the box lands in front of the agent, so the setup (100%, 75%, 50% or 25% of the falls can be picked up) decides how
hard it is. 3 seeds per method and setup; a run passes at 80% or more of its episodes and a task is learned when 2 of
3 runs pass. With the hard rule (one miss fails the episode, counted over the episodes with no miss) FARM learns 100%
and 75% but not 50% (1 of 3 runs) or 25% (0 of 3); ARM-FM learns 100%, 75% and 50% but not 25% (1 of 3); training with
no RM learns all four, 3 of 3 runs each. With the soft rule (a miss is only penalised, judged success over the 100
judged episodes) all three methods learn all four setups. A stricter count over the episodes whose first fall can be
picked up (70, 53 and 29 of 100 at 75%, 50% and 25%) leaves only 75%: at 50% ARM-FM and training with no RM reach
75.5% to 79.2% per run, and at 25% training with no RM reaches 72.4%. After a miss (hard rule, 27 runs): of 1774
falls that could be picked up, 1773 were; FARM picks the box up again in 88 of 462 episodes with a miss and carries it
out in none, ARM-FM in 51 of 528 and none, training with no RM in 529 of 529 and carries it out in all 529; with the
soft rule the passing FARM and ARM-FM runs pick up and carry out in all of their 470 and 468 episodes with a miss.
FARM's hard runs that solve no episode (75% run 2, 50% runs 1 and 2, 25% runs 1 to 3) leave the box: its hard
machine pays +12 for the exit with the box, +1 without it and -10 for a miss, and these runs exit without the box
in 70, 53 and 29 of 100 episodes, exactly their episodes with no miss. The two older tasks, hard rule, over the
episodes with no miss: `-backturn` FARM 3 of 3 runs, ARM-FM 0 of 3, training with no RM 3 of 3; `-noturn` FARM 0 of
3, ARM-FM 1 of 3, training with no RM 3 of 3. In these two tasks whether a fall can be picked up depends on
where the agent stands (first fall: 78 of 100 episodes for FARM and ARM-FM on `-noturn`, 49 for training with no RM), so
the thesis keeps the usual bar for them: on the 100 judged episodes `-backturn` is learned by FARM only and `-noturn`
by none. Against the most a run solves on `-noturn`, 78 episodes (a bar of 63), only one ARM-FM run passes (78; the
other runs solve 0, 0 for ARM-FM, 0, 0, 0 for FARM and 35, 35, 35 for training with no RM), so the count of the 60
tasks does not change.

**Evidence.** `evidence/replay-hard.json`, `replay-soft.json`, `replay-older.json`: 27, 18 and 18 runs, each run's 100
judged episodes (reset seeds 2000000-2000099) replayed with its final model, every fall with the cell the box
landed in, and the episode after a miss, without the action lists; `replay-*.md`: the tool's own tables.
`evidence/judge/`: the judge file of each run (90 files, the cards `tpl-chain-response-1-goal-carry` with `-p75`,
`-half`, `-p25`, `-backturn`, `-noturn` and `tpl-chain-response-soft-1-goal-carry` with `-p75`, `-half`, `-p25`).
`evidence/rm/`: the FARM and ARM-FM machines, hard and soft. `evidence/runs-fall-odds.yaml`: the run file of the
75% and 25% trainings. `check/box_fall_odds.py` recomputes every figure above from these files and exits 0: every
figure matches its `EXPECTED` block, which copies the thesis (section `sec:res-box`, appendix `app:res-boxcarry`).

**Gaps.** 3 seeds per method and setup, so one run decides a task at 2 of 3. One of the 1774 falls that could be
picked up was not (ARM-FM 75% run 1, episode 82), hence "1773 of 1774". The `forgive` replay mode is not stored in the
JSON files (they would pass the 1 MB limit; `replay-*.md` still has its tables); the thesis reports `dead` and the
training with no RM's own episodes. The 100% hard
setup has judge success only, no replay. The shares of falls a scripted agent can pick up are in `fall-rate/`, not
here. `replay-*.md` is the tool's output verbatim, so its wording for the intervals is the tool's, not the thesis's "95%
confidence interval". `evidence/` is about 9 MB, mostly the 90 judge files.

**Files.** `README.md`, `evidence/` (the three replays and their `.md`, `judge/`, `rm/`, `runs-fall-odds.yaml`),
`check/` (`box_fall_odds.py`, `box_after_miss.py`, `compact_replay.py`).

**Rerun** (no model call, no training, from the repository root in `RM_RL_env`): the check, `python
docs/paper/box-fall-odds/check/box_fall_odds.py`, standard library only. The replay, with the run folders under
`outputs/runs/bench__box-carry__<card>__<method>__ppo/seed<N>-*`: `PYTHONPATH=app python -P -W ignore
docs/paper/box-fall-odds/check/box_after_miss.py --out <dir> RUN [RUN ...]`, then `python
docs/paper/box-fall-odds/check/compact_replay.py <dir>/replay.json evidence/replay-hard.json`; the stored replays
agree with a fresh replay of the 75% FARM run 2 (all 100 `dead` episodes the same).

**Code.** The 75% and 25% worlds (`fall_turn` `three_quarters` and `quarter`) and the run file, `e2e0545c`. The
runs were trained with PPO, seeds 1 to 3, 1.5M steps: the half setup and the older tasks on 2026-11-22, the 75% and
25% setups and the soft 100% setup on 2026-12-03.
