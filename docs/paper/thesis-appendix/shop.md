- Was: Appendix E.11, "Shop tasks" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The tasks, bundles and run lists are in [`experiments/benchmark/shop/`](../../../experiments/benchmark/shop/). Evidence entries: [`docs/paper/shop-two-jobs/`](../shop-two-jobs/), [`docs/paper/shop-curriculum/`](../shop-curriculum/), [`docs/paper/shop-net-zero-pay/`](../shop-net-zero-pay/), [`docs/paper/shop-promise-cost/`](../shop-promise-cost/) and [`docs/paper/armfm-shop-start-final/`](../armfm-shop-start-final/).

# Shop tasks

Table E.11 marks what each method learns on the six shop tasks of the training experiment and on the five of them trained again with the environment's reward, the 11 shop tasks of Section 6.3.2. This section gives the clauses FARM chose for each task (Table E.12) and the judged success of each run on the two tasks with no serving rule (Table E.13). On the four tasks with a serving rule, `shop-serve`, `shop-full`, `shop-quiet-first` and `shop-boil`, each of the three runs of FARM, of training with no RM and of FARM with the environment's reward serves 0 orders per judged episode.

**Table E.11. The shop tasks.** FARM learns the siren task, its copy with the environment's reward and the pot task. No agent serves an order. A check marks a job that the task holds, and `shop-quiet-first` adds to the jobs of `shop-full` a rule against serving while the siren rings. FARM's RM is given as states / transitions. Under *Learned*, ● marks a task learned, ○ a task trained and not learned, and -- a task not trained. The last column is the second training of five of the six tasks. ARM-FM's RM was not built on any shop task. Table E.12 gives the clauses, and Table E.13 the judged success of each run on the two tasks with no serving rule.

| Task | Jobs in the task / Serving | Jobs in the task / Falls | Jobs in the task / Siren | Jobs in the task / Pot | FARM's RM | Learned / FARM | Learned / no RM | Learned / FARM with the environment's reward |
|---|---|---|---|---|---|---|---|---|
| `shop-siren` |  |  | ✓ |  | 2 / 2 | ● | ○ | ● |
| `shop-pot` |  |  |  | ✓ | 2 / 2 | ● | ● | -- |
| `shop-serve` | ✓ | ✓ |  |  | 17 / 406 | ○ | ○ | ○ |
| `shop-full` | ✓ | ✓ | ✓ |  | 33 / 2,094 | ○ | ○ | ○ |
| `shop-quiet-first` | ✓ | ✓ | ✓ |  | 33 / 4,284 | ○ | ○ | ○ |
| `shop-boil` | ✓ | ✓ | ✓ | ✓ | 65 / 10,662 | ○ | ○ | ○ |

Of the 42 trained agents, 33 of them FARM's and 9 trained with no RM, none serves an order (95% confidence interval 0% to 8%). Of these agents, 12 are judged only on tasks with no serving rule. The environment itself allows serving, since the scripted plan serves 6.24 to 7.24 orders per episode on the four tasks with a serving rule.

**Table E.12. FARM's clauses on the shop tasks.** From `shop-full` on, each shop task holds the clauses of a smaller task plus one. Below the line are the tasks of the first two levels of Table 5.2, delivering and taking orders, and of delivering with the siren. The third level trains on the RM of `shop-serve`, and the siren level and the last level on that of `shop-full`. All clauses are hard, and their LTLf is in Table 3.1.

| Task | Clauses chosen by FARM |
|---|---|
| `shop-siren` | Response(`siren_ringing`, `switch_toggled`) |
| `shop-pot` | Response(`pot_boiling`, `stove_fixed`) |
| `shop-serve` | Response(`client_arrived`, `order_taken`) |
| `shop-serve` | Response(`order_taken`, `food_prepared`) |
| `shop-serve` | Response(`food_prepared`, `order_served`) |
| `shop-serve` | ChainResponse(`food_fell`, `holding_food`) |
| `shop-full` | the clauses of `shop-serve` |
| `shop-full` | Response(`siren_ringing`, `switch_toggled`) |
| `shop-quiet-first` | the clauses of `shop-full` |
| `shop-quiet-first` | Absence(`served_while_ringing`) |
| `shop-boil` | the clauses of `shop-full` |
| `shop-boil` | Response(`pot_boiling`, `stove_fixed`) |
| **Below the line** |  |
| `shop-ladder-deliver` | Response(`client_arrived`, `order_served`) |
| `shop-ladder-deliver` | ChainResponse(`food_fell`, `holding_food`) |
| `shop-ladder-order-deliver` | Response(`client_arrived`, `order_taken`) |
| `shop-ladder-order-deliver` | Response(`order_taken`, `order_served`) |
| `shop-ladder-order-deliver` | ChainResponse(`food_fell`, `holding_food`) |
| `shop-ladder-deliver-siren` | the clauses of `shop-ladder-deliver` |
| `shop-ladder-deliver-siren` | Response(`siren_ringing`, `switch_toggled`) |

**Table E.13. The shop tasks, run by run.** FARM learns `shop-siren`, its copy with the environment's reward and `shop-pot`, and no run serves an order. The last three columns are the second training of five of the six shop tasks, and `shop-pot` is not trained twice. A task not trained is marked --.

| Task | Judged success per run / FARM / 1 | Judged success per run / FARM / 2 | Judged success per run / FARM / 3 | Judged success per run / no RM / 1 | Judged success per run / no RM / 2 | Judged success per run / no RM / 3 | Judged success per run / FARM with the environment's reward / 1 | Judged success per run / FARM with the environment's reward / 2 | Judged success per run / FARM with the environment's reward / 3 |
|---|---|---|---|---|---|---|---|---|---|
| `shop-siren` | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 1.00 | 1.00 | 0.81 | 1.00 |
| `shop-pot` | 1.00 | 1.00 | 0.00 | 1.00 | 1.00 | 1.00 | -- | -- | -- |

**Settings of the shop experiments.** Some of the 11 shop tasks among the 60, five of which add the environment's reward to FARM's RM, also ask the agent to tend a pot, which boils over by itself and keeps boiling until the agent turns the stove down with empty hands. The experiments of Section 6.4.3 leave the pot out. The rules on the siren and on falling food ask nothing while their event is off, so every RM of Table 5.2 holds the hard rule on falling food, even at the levels where no food falls, and since each rule that waits for an answer nearly doubles the RM, it grows from 5 to 33 states.

In the growing shop, the RM, the agent's policy and its count of steps carry on from one size to the next. The events that come on later do so in the same shop. In the grown shop they come on at 3x3, and the shop then grows to 7x7. FARM trains each of these tasks on an RM that already holds the rule on its event, and in the curriculum of tasks it trains every stage under the RM of the full shop. To move on from a stage, over its last 100 finished training episodes, the agent must serve 60% of the orders that the task's solving plan serves in that stage, and also catch 90% of the falls and turn off 90% of the sirens when these events are on. Two setups, the grown shop with food that falls from the start and the 8x8 shop with the falls held back, move on instead once the agent serves 10 orders per episode on average over the same 100 episodes.

**Falling food from the start.** Section 6.4.3 compares serving with an event that comes on only once the agent serves and serving with the event on from the start. Table E.14 gives the second for the two lower levels, delivering and taking orders, with food that falls from the start.

**Table E.14. Falling food from the start.** Which of the two lower levels FARM and training with no RM learn with food that falls from the start, with 3 runs per task, shop and method. ✓ marks a task learned, ✗ a task trained and not learned, and ... a shop not trained. The grown shop goes from 3x3 to 7x7, moves on once the agent serves 10 orders per episode, and is judged at 7x7.

| Task | 3x3 / FARM | 3x3 / no RM | 5x5 / FARM | 5x5 / no RM | 7x7 / FARM | 7x7 / no RM | 8x8 / FARM | 8x8 / no RM | Grown / FARM | Grown / no RM |
|---|---|---|---|---|---|---|---|---|---|---|
| Deliver + falls | ✓ | ✓ | ✗ | ✓ | ✗ | ✓ | ✗ | ✓ | ✗ | ... |
| Take the order + falls | ✓ | ✓ | ✗ | ✓ | ✗ | ✓ | ✗ | ✓ | ✓ | ... |

FARM learns both tasks in the 3x3 shop and taking orders in the grown shop, while training with no RM learns both in every fixed shop, and the runs do not show why the falls stop FARM and not training with no RM. Holding the falls back in the default 8x8 shop until the agent serves 10 orders per episode does not get FARM to learn either task, as each passes in 1 of 3 runs, although the two runs that pass pick up every fall of their judged episodes on the very next move. With the siren on as well, not even delivering is learned, since neither method passes any of its 9 runs on delivering with both events in the 3x3, 5x5 and 7x7 shops.

**The siren without an RM.** On delivering with the siren, training with no RM never turns the siren off in 11 of its 12 runs, while in the 3x3 shop its agents still deliver about as many orders as FARM's. The shop's own reward penalises a ring only once waiting clients have heard it for longer than three times the walk from the counter to the switch, so for the eight of these runs that serve, the penalty adds up to between -0.1 and -1.5 per episode, against +19 to +22 for serving, so the shop's own reward makes ignoring the siren nearly free. On cooking with the siren at 5x5, in turn, the runs of training with no RM that pass turn off nearly every ring.
