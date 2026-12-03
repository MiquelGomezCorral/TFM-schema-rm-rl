- Was: Appendix E.6, "Box-carry tasks" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The tasks, bundles and run lists (`runs.yaml`, `runs-fall-odds.yaml`, `runs-fall-turn.yaml`) are in [`experiments/benchmark/box-carry/`](../../../experiments/benchmark/box-carry/). Evidence entries: [`docs/paper/fall-rate/`](../fall-rate/), [`docs/paper/box-fall-odds/`](../box-fall-odds/), [`docs/paper/box-chain-solver/`](../box-chain-solver/) and [`docs/paper/reward-loops-and-rounds/`](../reward-loops-and-rounds/).

# Box-carry tasks

In the box-carry environments a box falls into a cell next to the agent, and the task asks the agent to pick it up again. Five tasks run in these environments. All three methods learn `cx-box-carry`, `tpl-chain-response-1-goal-carry` and `tpl-chain-response-1-nogoal-carry`, with a judged success of 1.00 on every run. On `tpl-chain-response-1-goal-carry`, the next move can pick up every fall. The tasks `tpl-chain-response-1-goal-carry-backturn` and `tpl-chain-response-1-goal-carry-noturn` have the text of `tpl-chain-response-1-goal-carry`, but in them the box does not always land where the next move can pick it up (Table E.5). On the first, FARM's agents still pick up every fall. On the second no agent can: the first fall can be picked up in at most 78 of the 100 judged episodes of a run, so no run reaches the success of 0.8 that it needs to pass. FARM's agents then do what they do in the setups of Table 6.8: they pick the box up after the first fall when they can, put it down and walk to the exit without it. A bar that an agent can reach does not change this. The most that any run solves on this task is 78 of its 100 judged episodes, so a run would need 63 of them to pass, and only one does: one run of ARM-FM solves 78, its other two and the three of FARM solve none, and the three of training with no RM solve 35 each. The task therefore counts as not learned for all three methods. Counted instead as in Section 6.4.1, over the episodes in which a run meets no fall that it cannot pick up, training with no RM would pass, since each of its runs solves all 35 of them. We do not count it so here because, unlike in the setups of Table 6.8, whether a fall can be picked up depends on what the agent does: the first fall can be picked up in 78 episodes for FARM and ARM-FM, and in 49 for training with no RM.

Table 6.8 names each setup after the share of falls that the next move can pick up. The 100% setup is `tpl-chain-response-1-goal-carry`. The other three are tasks outside the 60 with the same text, `tpl-chain-response-1-goal-carry-p75`, `tpl-chain-response-1-goal-carry-half` and `tpl-chain-response-1-goal-carry-p25`. In them, the box lands where the next move can pick it up in 75%, 50% or 25% of the falls, and where it cannot in the others. The soft tasks are `tpl-chain-response-soft-1-goal-carry` and its copies `tpl-chain-response-soft-1-goal-carry-p75`, `tpl-chain-response-soft-1-goal-carry-half` and `tpl-chain-response-soft-1-goal-carry-p25`.

**Table E.5. Box-carry tasks.** FARM learns `tpl-chain-response-1-goal-carry-backturn`, and no method learns `tpl-chain-response-1-goal-carry-noturn`. These are the two box-carry tasks on which the methods differ. Under *Learned*, ● marks a task learned and ○ a task trained and not learned.

| Task | Method | Learned | Judged success per run / 1 | Judged success per run / 2 | Judged success per run / 3 |
|---|---|---|---|---|---|
| `tpl-chain-response-1-goal-carry-backturn` | FARM | ● | 1.00 | 1.00 | 1.00 |
| `tpl-chain-response-1-goal-carry-backturn` | ARM-FM | ○ | 0.00 | 0.00 | 0.00 |
| `tpl-chain-response-1-goal-carry-backturn` | no RM | ○ | 0.41 | 0.68 | 0.68 |
| `tpl-chain-response-1-goal-carry-noturn` | FARM | ○ | 0.00 | 0.00 | 0.00 |
| `tpl-chain-response-1-goal-carry-noturn` | ARM-FM | ○ | 0.00 | 0.00 | 0.78 |
| `tpl-chain-response-1-goal-carry-noturn` | no RM | ○ | 0.35 | 0.35 | 0.35 |

**Runs of each setup.** Table E.6 gives the three runs of every setup of Table 6.8. With the rule hard, an entry gives, of the 100 judged episodes of the run, those that it solves over those in which it meets no fall that it cannot pick up. An agent that carries the box on meets a second fall in almost half of the episodes, and one that puts the box down after the first fall meets none, so more of its episodes can be solved. Counted instead over the episodes whose first fall can be picked up, the most that any agent can solve, all three methods still learn the 75% setup, but none learns the 50% or the 25% setup: ARM-FM and training with no RM solve 75.5% to 79.2% of them in the 50% setup, and training with no RM 72.4% in the 25% setup. With the rule soft, an entry gives the judged success of the run.

**Table E.6. Runs of the falling box.** The three runs of each setup of the falling box, for each method. With the rule hard, an entry gives, of the 100 judged episodes of the run, those that it solves over those in which it meets no fall that it cannot pick up, and with the rule soft, the judged success of the run.

| Setup | Method | Hard rule, solved / can be solved / 1 | Hard rule, solved / can be solved / 2 | Hard rule, solved / can be solved / 3 | Soft rule, judged success / 1 | Soft rule, judged success / 2 | Soft rule, judged success / 3 |
|---|---|---|---|---|---|---|---|
| 100% | FARM | 100/100 | 100/100 | 100/100 | 1.00 | 1.00 | 1.00 |
| 100% | ARM-FM | 100/100 | 100/100 | 100/100 | 1.00 | 1.00 | 0.00 |
| 100% | no RM | 100/100 | 100/100 | 100/100 | 1.00 | 1.00 | 1.00 |
| 75% | FARM | 61/61 | 0/70 | 61/61 | 1.00 | 1.00 | 1.00 |
| 75% | ARM-FM | 38/60 | 60/61 | 62/62 | 1.00 | 1.00 | 1.00 |
| 75% | no RM | 62/62 | 61/61 | 62/62 | 1.00 | 1.00 | 1.00 |
| 50% | FARM | 0/53 | 0/53 | 53/53 | 1.00 | 1.00 | 0.00 |
| 50% | ARM-FM | 42/42 | 41/41 | 40/42 | 0.00 | 1.00 | 1.00 |
| 50% | no RM | 41/41 | 40/40 | 42/42 | 1.00 | 1.00 | 1.00 |
| 25% | FARM | 0/29 | 0/29 | 0/29 | 1.00 | 1.00 | 1.00 |
| 25% | ARM-FM | 20/20 | 11/21 | 0/23 | 1.00 | 1.00 | 1.00 |
| 25% | no RM | 21/21 | 21/21 | 21/21 | 1.00 | 1.00 | 1.00 |
