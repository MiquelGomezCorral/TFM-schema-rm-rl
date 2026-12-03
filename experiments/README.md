# Experiments

This folder holds everything the experiments of the thesis need: the tasks, the RMs built for them, the lists of training runs, the settings and the scripts. The numbers and pages that report them are in [`docs/paper/`](../docs/paper/), and [`docs/paper/INDEX.md`](../docs/paper/INDEX.md) lists them. The text of the appendix sections cut from the thesis on 2026-12-03 is in [`docs/paper/thesis-appendix/`](../docs/paper/thesis-appendix/).

## Four ideas to start

- **A task** is a plain-language instruction for an agent in an environment, such as "Use the key to open the door, then reach the goal" in DoorKey. Beside its text a task holds the answers accepted as right, its scripted plans (a plan that solves it and plans that break named rules) and, on some tasks, the same task worded in other ways, called variations.
- **An RM** (Reward Machine) is a small automaton that reads what happens in the environment and pays the agent a reward at each step. A right RM pays for what the task asks. FARM builds it from rule clauses that a language model, the Generator, picks among eight Declare templates. A second model, the Critic, reviews the choice.
- **A bundle** is one generated RM with everything training needs: the RM text, the labeling that tells the RM what happened, a description of each state, the embeddings of those descriptions, the manifest and the record of the attempts. It lives in `experiments/benchmark/<group>/bundles/<method>/<task id>/`. A variation of a task is stored beside it as `<task id>~p<k>`.
- **A run** is one training of one task with one method. Its heavy output, such as checkpoints, goes to `outputs/runs/bench__<suite>__<task id>__<method>__<learner>/`, which Git ignores. After training, a judge plays the agent for a number of episodes (an episode is one play, from the first step to the last) and decides whether the task is done. A run list is a `runs*.yaml` file that names the tasks, the methods, the number of runs and the steps of a batch of runs.

The three **methods** train the same learner and differ in the reward:

- **FARM**: the agent trains on the reward of the RM that FARM's compiler builds.
- **ARM-FM**: the agent trains on the reward of an RM that the Generator writes as text. This is our rebuilt version of the method that FARM extends.
- **no RM**: the agent trains on the environment's own reward.

A **group** is a folder of `experiments/benchmark/` that holds the tasks of one family, such as `templates/` or `shop/`. The thesis has eight groups (Table 5.1).

## From task to result

1. `scripts/generate.sh` builds the bundles of every group for FARM and ARM-FM (generation).
2. `scripts/train.sh <group>` trains the group from its `runs.yaml` (training). A group with several run lists is trained with `python app/main.py run-suite --suite <run list>`.
3. `scripts/evaluate.sh <group>` judges the runs and writes the results to `outputs/results/<group>/`.

Each step is explained in [`benchmark/REPRODUCE.md`](benchmark/REPRODUCE.md). Run everything from the repository root, inside the `RM_RL_env` Conda environment. The training settings are the files in [`benchmark/configs/`](benchmark/configs/); this note does not repeat their values.

## The experiments of the thesis

The experiments follow the order of Chapters 5 and 6. Section, table and figure numbers of the main text are those of the thesis on 2026-12-03. An appendix section that left the thesis is given as a link to its note in [`docs/paper/thesis-appendix/`](../docs/paper/thesis-appendix/). An appendix section that stays is named without a number. "Numbers" names the folder of `docs/paper/` that holds the results. A run list is named by its file, inside the group folder.

### The benchmark tasks (Section 5.1, Table 5.1)

| Item | Where |
|---|---|
| Asked | What the 126 tasks are, in eight groups, and which of them are trained. |
| Tasks | `tasks.json` of [`base/`](benchmark/base/) (7), [`pilot/`](benchmark/pilot/) (2), [`complex/`](benchmark/complex/) (6), [`templates/`](benchmark/templates/) (80), [`box-carry/`](benchmark/box-carry/) (14 in the thesis), [`forcing/`](benchmark/forcing/) (4), [`forced-start/`](benchmark/forced-start/) (2) and [`shop/`](benchmark/shop/) (11 in the thesis). The `train` flag of a task and the `only:` list of a run list decide which tasks train, so a count of `train: true` in a file can differ from the thesis. |
| Run lists | None. These are the inputs of the other experiments. |
| Numbers | `s4-card-set` (the tasks and their scripted plans), `benchmark-coverage` (which rule shapes the training tests), `idle-passable-tasks` (the 18 tasks that an agent which only waits passes), `card-verdict-counterexamples`, `card-list`. |
| Thesis | Section 5.1, Table 5.1, and the section "The benchmark tasks" of the Appendix Evaluation details. The fuller text of that section is in [`evaluation-details.md`](../docs/paper/thesis-appendix/evaluation-details.md). |

### Generation of the RMs (Sections 5.2 and 6.1)

| Item | Where |
|---|---|
| Asked | FARM and ARM-FM are each asked for one RM per variation of 52 tasks, 266 RMs per method, and no agent trains yet. Whether the RMs are built, right, of what size and the same across variations is measured. |
| Tasks and RMs | Task files as above. RMs: `bundles/farm/` and `bundles/arm-fm/` of each group. The frozen set of the final run leaves out `armfm-paper/` and `xland/`. ARM-FM's shop RMs were regenerated on the freeze in `shop/bundles-freeze/arm-fm/`. |
| Run lists | None. `scripts/generate.sh` runs the generation with 10 counted attempts for each method. |
| Output | The bundles (committed), with a `<task id>.status.json` and check files beside each (committed) and a `.log` (not committed). |
| Numbers | `generation-table`, `reward-loops-and-rounds`, `armfm-failure-kinds`, `armfm-shop-start-final`, `plan-check-validation`, `wrong-clauses-at-max`, `clause-choice`, `attempt-counting`, `critic-outage-retry`. |
| Thesis | Sections 5.2 and 6.1, Tables 6.1 to 6.4, Figures 6.1 and 6.2, and the section "Qualitative evaluation of the RMs" of the Appendix Evaluation details (fuller text in [`evaluation-details.md`](../docs/paper/thesis-appendix/evaluation-details.md)). Notes of the sections that left the thesis: [`retries-and-critic.md`](../docs/paper/thesis-appendix/retries-and-critic.md), [`rms-built-and-rounds.md`](../docs/paper/thesis-appendix/rms-built-and-rounds.md), [`accepted-answers-choice.md`](../docs/paper/thesis-appendix/accepted-answers-choice.md) and [`armfm-rms-not-built.md`](../docs/paper/thesis-appendix/armfm-rms-not-built.md). |

### Language models and thinking levels (Sections 5.2.3 and 6.2)

| Item | Where |
|---|---|
| Asked | How the share of right RMs and the time per RM change with the thinking level and with the language model. Only FARM's generation runs, on 46 texts, three times each (138 runs per setting). |
| Tasks | The 46 texts are the `CASES` list of `docs/paper/level-benchmark-freeze/check/level-bench.sh`. The tasks of the other models are in `docs/paper/other-llms-by-level/evidence/cards/`. |
| Run lists | None, and no `experiments/` bundles. The records of every run are in the `records/` folders of the entries. |
| Numbers | `level-benchmark-freeze`, `other-llms-by-level`, `model-comparison`. |
| Thesis | Sections 5.2.3 and 6.2, Table 6.5, Figures 6.3 and 6.4, and the note [`thinking-levels.md`](../docs/paper/thesis-appendix/thinking-levels.md). |

### Choosing the learner (Section 5.3.1)

| Item | Where |
|---|---|
| Asked | Which learner and which PPO setting to train every task with. |
| Tasks | The two tasks of [`pilot/`](benchmark/pilot/). |
| Run lists | `pilot/runs.yaml` (DQN and PPO) and the run lists of [`tuning/ppo/`](benchmark/tuning/ppo/). |
| Output | `outputs/runs/`, not committed. The setting is the file `ppo.yaml` of [`configs/`](benchmark/configs/). |
| Numbers | `x1-ppo-tune`, `x2-dqn-crm`. |
| Thesis | Section 5.3.1, and the note [`models-and-settings.md`](../docs/paper/thesis-appendix/models-and-settings.md), which holds the table of PPO settings. |

### Training on the tasks of the ARM-FM paper (Sections 5.3.3 and 6.3.1)

| Item | Where |
|---|---|
| Asked | Whether FARM, ARM-FM and no RM learn the tasks that the ARM-FM paper trains on, in MiniGrid and in XLand-MiniGrid, and two ablations of the XLand training. |
| Tasks | [`armfm-paper/`](benchmark/armfm-paper/) (6 tasks, none in the 60) and [`xland/`](benchmark/xland/) (8 tasks, the rulesets of the paper's Figures 9 and 10). The RMs are in their `bundles/`, and the right-answer RMs of XLand come from `scripts/build_xland_reference.py`. |
| Run lists | `armfm-paper/runs.yaml` (DoorKey 5x5 and 8x8, 1.5M steps), `armfm-paper/runs-5m.yaml` (DoorKey 16x16 and UnlockToUnlock, 5M steps), `armfm-paper/runs-doorkey-fixed-seeds.yaml` (DoorKey 16x16 on one layout, FARM and ARM-FM), `xland/runs.yaml` (single tasks and the task mixes), `xland/runs-mix5-noemb.yaml` and `xland/runs-mix5-normreward.yaml` (the two ablations, ARM-FM only). |
| Numbers | `armfm-baseline-results`, with the figures in `results-figures`. |
| Thesis | Sections 5.3.3 and 6.3.1, Table 6.6, the section "The tasks of the ARM-FM paper" of the Appendix Evaluation details, and the note [`armfm-paper-tasks.md`](../docs/paper/thesis-appendix/armfm-paper-tasks.md), which holds the per-task results and the two figures of the paper's tasks. |

### Training on the 60 tasks (Sections 5.3 and 6.3.2)

| Item | Where |
|---|---|
| Asked | Which tasks each method learns, over the 60 tasks chosen to stand for the 126, and how well the agents follow the soft rules. A judge decides, 100 judged episodes per run. |
| Tasks and RMs | Task files and bundles of [`base/`](benchmark/base/), [`templates/`](benchmark/templates/), [`complex/`](benchmark/complex/), [`box-carry/`](benchmark/box-carry/), [`forcing/`](benchmark/forcing/), [`forced-start/`](benchmark/forced-start/), [`pilot/`](benchmark/pilot/) and [`shop/`](benchmark/shop/). |
| Run lists | `runs.yaml` of `base/`, `templates/`, `complex/`, `box-carry/`, `forcing/`, `forced-start/` and `pilot/`. For the shop: `shop/runs-level1.yaml`, `shop/runs-levels2-5.yaml`, `shop/runs-pot.yaml`, `shop/runs-no-rm.yaml` and, with the environment's reward added to FARM's, `shop/runs-level1-shop-reward.yaml` and `shop/runs-levels2-5-shop-reward.yaml`. The training steps and runs per group are in the training settings table of the section "Empirical evaluation in a real environment" of the Appendix Evaluation details. The fuller text is in [`evaluation-details.md`](../docs/paper/thesis-appendix/evaluation-details.md). |
| Output | `outputs/runs/` and `outputs/results/`, not committed. `scripts/results_table.py` and `scripts/judge_runs.py` read them. |
| Numbers | `results-figures` (counts and figures), `soft-breaks-vs-idle` and `soft-break-quality` (soft rules), `idle-passable-tasks`. The repository holds the totals, not a table of every run. |
| Thesis | Sections 5.3 and 6.3.2, Table 6.7, Figure 6.5, the section "Empirical evaluation in a real environment" of the Appendix Evaluation details, and the note [`soft-rules-per-task.md`](../docs/paper/thesis-appendix/soft-rules-per-task.md). |

### A right RM is not enough (Section 6.3.3)

| Item | Where |
|---|---|
| Asked | Why agents do not learn some tasks even with a right RM: the reward before the goal, the training time and the size of the environment. |
| Tasks | The tasks of the 60 above, and the two tasks that name every step of BlockedUnlockPickup (note [`tasks-naming-every-step.md`](../docs/paper/thesis-appendix/tasks-naming-every-step.md)). |
| Run lists | The runs of the 60 tasks. The side tests with more steps (4.5M) and with other KeyCorridor room sizes have no run list in Git as far as the files show. |
| Numbers | None in `docs/paper/` as far as the files show. |
| Thesis | Section 6.3.3, and the note [`tasks-naming-every-step.md`](../docs/paper/thesis-appendix/tasks-naming-every-step.md). |

### A falling box (Section 6.4.1, Table 6.8)

| Item | Where |
|---|---|
| Asked | Whether agents learn a rule they cannot always meet, "whenever the box falls, pick it up on your very next move", when 100%, 75%, 50% or 25% of the falls can be picked up on the next move. |
| Tasks and RMs | [`box-carry/`](benchmark/box-carry/), in the service room with a carrying start ([`envs/service-room-carry/`](benchmark/envs/service-room-carry/)). Check: `scripts/check_service_room_carry.py`. |
| Run lists | `box-carry/runs.yaml`, `box-carry/runs-fall-turn.yaml` and `box-carry/runs-fall-odds.yaml`. |
| Numbers | `fall-rate`, `box-fall-odds`, `box-chain-solver`, `s3-event-room`. |
| Thesis | Section 6.4.1, Table 6.8, and the note [`box-carry-tasks.md`](../docs/paper/thesis-appendix/box-carry-tasks.md). |

### The zombie lanes (Section 6.4.2, Table 6.9)

| Item | Where |
|---|---|
| Asked | Whether an agent guards the one lane its hard rule names, when the task also asks for the other lanes, with the lanes moved closer, with the early end and with cacti that stun. |
| Tasks and RMs | The two lane tasks `lanes-guard` and `lanes-rules` are in [`forcing/`](benchmark/forcing/). The closer lanes are in [`lanes-spacing/`](benchmark/lanes-spacing/) and the cacti in [`lanes-plants/`](benchmark/lanes-plants/). Three task files of 2026-12-03 hold the tasks of the redesign: `lanes-spacing/tasks-sides-end.json` (the top lane and the other lanes, with the early end), `lanes-spacing/tasks-end.json` (no RM, with the early end) and `lanes-plants/tasks-cacti.json` (the top lane and the soft rule on cacti). Two of the four FARM RMs of Table 6.9 were compiled from clauses chosen by hand: the bundles `lanes-spacing/bundles/farm/lanes-sides` and `lanes-plants/bundles/farm/lanes-guard-cacti`. The other two are the Generator's RMs of the 60 tasks, in `forcing/bundles/farm/`. Environment: [`envs/minigrid-lanes/`](benchmark/envs/minigrid-lanes/). Check: `scripts/check_forcing.py`. |
| Run lists | In `lanes-spacing/`: `runs-farm.yaml`, `runs-no-rm.yaml`, `runs-arm-fm.yaml`, `runs-farm-both.yaml`, `runs-farm-spacing3.yaml`, `runs-no-rm-spacing3.yaml`, `runs-farm-both-spacing3.yaml`, `runs-no-rm-end.yaml` and `runs-farm-sides-end.yaml`. In `lanes-plants/`: `runs-farm.yaml`, `runs-farm-both.yaml`, `runs-farm-cacti.yaml`, `runs-no-rm-kill.yaml` and the other `runs-no-rm-*.yaml` lists. The note names the run lists that feed each row of Table 6.9. |
| Numbers | `lanes-spacing`, `lanes-cacti`, `lanes-env-reward`, `zombie-garden-warm-start`. These entries describe the first design of the experiment. The results of the redesign of 2026-12-03 are in the first part of the note, from the two plan tables of the author's clone. No entry of `docs/paper/` holds them as far as the files show. |
| Thesis | Section 6.4.2, Table 6.9, and the note [`zombie-lanes.md`](../docs/paper/thesis-appendix/zombie-lanes.md). The thesis links it for "the settings of every version". Its first part gives the environment versions, the tasks, the RMs, the run lists and the results as the thesis reports them. Its second part, "The first design", is the appendix section that left the thesis. |

### The shop (Section 6.4.3, Tables 6.10 to 6.12)

| Item | Where |
|---|---|
| Asked | How an agent behaves when the task asks for several things at once, and how many it can learn together: five levels (deliver, take orders, cook, siren, falling food) in shops of three sizes, a shop that grows, events that come on later, and a curriculum of tasks. ARM-FM is left out because it built no RM for the shop. |
| Tasks and RMs | [`shop/`](benchmark/shop/) (`tasks.json`, `bundles/`). Environment: [`envs/shop/`](benchmark/envs/shop/) and [`envs/shop-pot/`](benchmark/envs/shop-pot/). Check: `scripts/check_shop.py`. |
| Run lists | Levels in shops of three sizes and the growing shop: `shop/runs-size-farm.yaml`, `shop/runs-size-no-rm.yaml`, `shop/runs-grid-s1*.yaml`, `shop/runs-grid-s23*.yaml` and `shop/runs-grow.yaml`. Events that come on later: `shop/runs-two-farm.yaml` and `shop/runs-two-no-rm.yaml`. Falling food held back: `shop/runs-curriculum.yaml` and `shop/runs-curriculum-shop.yaml`. Curriculum of tasks: `shop/runs-task-curriculum-farm.yaml` and `shop/runs-task-curriculum-no-rm.yaml`. The files do not say which of the size and grid lists back Table 6.10. |
| Numbers | `shop-two-jobs` (Table 6.11), `shop-curriculum` (carries a correction of 2026-12-03: the retrain, which the thesis reports, passes 2 of 12), `shop-net-zero-pay`, `shop-promise-cost`, `armfm-shop-start-final`. The per-run numbers of the other run lists stay in `outputs/runs/`, not in Git. |
| Thesis | Section 6.4.3, Tables 6.10 to 6.12, and the note [`shop.md`](../docs/paper/thesis-appendix/shop.md). |

### Not used by the thesis, as far as the files show

- [`benchmark/ablation/`](benchmark/ablation/): RMs with one reward part off. Evidence: `s8-sequence-switch-table`.
- [`benchmark/smoke/`](benchmark/smoke/): three tasks for a quick generation test.
- [`benchmark/tuning/ppo-diagnostic/`](benchmark/tuning/ppo-diagnostic/): a diagnostic of PPO on UnlockPickup and DoorKey.
- [`benchmark/shop-ground-up/`](benchmark/shop-ground-up/): hand-built and rescaled shop RMs.
- [`benchmark/closed-set.json`](benchmark/closed-set.json) and [`benchmark/prompt-budget.md`](benchmark/prompt-budget.md): the tasks that `generate.sh` generates first, and the gate that must say `decision:` before it runs the full suites.

## What every folder holds

### `benchmark/`: the thesis benchmark

Files:

- [`REPRODUCE.md`](benchmark/REPRODUCE.md): how to rerun everything, step by step.
- [`closed-set.json`](benchmark/closed-set.json): eight tasks (`template-only`, `simple-rule` and `base` groups of ids) that `generate.sh` generates first.
- [`prompt-budget.md`](benchmark/prompt-budget.md): the count of worked examples per prompt and the `decision:` line that `generate.sh` reads before the full suites.

Groups, each with `tasks.json`, `bundles/`, a `runs.yaml` and usually its own `README.md`:

- [`base/`](benchmark/base/): the four MiniGrid key levels of the ARM-FM paper. Also `kc-page-*` folders of KeyCorridor RMs, where `kc-page-s6r3/` archives the old S6R3 RMs (see `keycorridor-room-size`).
- [`templates/`](benchmark/templates/): one task per Declare template, hard or soft, with or without a goal. Also `bundles-side/` (RMs kept apart from `bundles/`), `traces/` and `*-r0/` folders that keep earlier RMs (`templates/README.md` names `order-rule-r0/` as the old bundle).
- [`complex/`](benchmark/complex/): longer tasks, rules alone, several rules and events. Also `ablation.json` and `mixes-example.yaml`.
- [`box-carry/`](benchmark/box-carry/): the box tasks with a carrying start in the service room.
- [`forcing/`](benchmark/forcing/): zombie lanes and `KeyGift`, where the environment keeps triggering the rule. Also `reference/` with the right-answer RMs.
- [`forced-start/`](benchmark/forced-start/): two key-level tasks that start with a step already done.
- [`pilot/`](benchmark/pilot/): two base tasks on one fixed layout, for the learner pilot.
- [`shop/`](benchmark/shop/): the shop tasks and 24 run lists. Also `bundles-freeze/` (ARM-FM RMs regenerated on the freeze), `bundles-large/` (gzipped files over 1 MB) and `bundles-promise-cost/`.
- [`armfm-paper/`](benchmark/armfm-paper/): the ARM-FM paper's MiniGrid tasks that the benchmark lacked.
- [`xland/`](benchmark/xland/): the paper's XLand-MiniGrid rulesets, with `reference/` and task mixes.
- [`lanes-spacing/`](benchmark/lanes-spacing/): lane tasks with the lanes closer together, and their run lists.
- [`lanes-plants/`](benchmark/lanes-plants/): lane tasks with plants and cacti, and their run lists.
- [`ablation/`](benchmark/ablation/): RMs with one reward part off.
- [`smoke/`](benchmark/smoke/): three tasks for a quick generation test.
- [`shop-ground-up/`](benchmark/shop-ground-up/): hand-built and rescaled shop RMs, with their runs.

Support folders:

- [`envs/`](benchmark/envs/): one folder per environment, with `environment.md` (the facts) and `environment-code.md` (the implementation). The task files point to these.
- [`configs/`](benchmark/configs/): the learner settings (`ppo.yaml`, `ppo-shop.yaml`, `ppo-onehot.yaml`, `dqn.yaml`).
- [`scripts/`](benchmark/scripts/): the drivers `generate.sh`, `train.sh` and `evaluate.sh`, the builders, the live checks of the environments, the analysis tools and `cluster/`.
- [`tuning/`](benchmark/tuning/): the PPO tuning (`ppo/`) and the PPO diagnostic (`ppo-diagnostic/`).

### `dev/`: development material, kept apart from the benchmark

- [`arm-fm/`](dev/arm-fm/): the catalogue of the environments of the ARM-FM paper, one folder each, with `environment.md`, task lists, the paper's RMs where they are printed, `state_descriptions/` and `paper-dqn-targets.json`. Start with its `README.md`.
- [`benchmark/`](dev/benchmark/): an earlier held-out set of 37 template tasks over 8 environments, used to check which clauses the compiler picks. It is not the thesis benchmark.
- [`model-compare/`](dev/model-compare/): `cli_engine.py`, an adapter that answers the app's model requests through a command-line client and logs every request.
- [`multitaxi/`](dev/multitaxi/): the MultiTaxi environment description.

## What goes into Git

| Committed | Not committed |
| --- | --- |
| RM bundles | Logs |
| Task files and the closed-set list | Checkpoints and models |
| Trace records of the scripted plans | Run folders (`outputs/runs/`) |
| Result summaries (CSV and JSON) | Plotly HTML and GIFs |

Bundles are small text files, so each RM stays next to the code that made it. The heavy output of training and evaluation goes under `outputs/`, which Git ignores. A few bundle files over 1 MB are kept gzipped in `benchmark/shop/bundles-large/`.
