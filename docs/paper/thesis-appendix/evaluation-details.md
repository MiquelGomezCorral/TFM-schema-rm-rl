- Was: Appendix D, "Evaluation details", sections D.1 "The benchmark tasks", D.2 "Empirical evaluation in a real environment" and D.3 "Qualitative evaluation of the RMs" (the rest of the appendix, "The tasks named in the thesis", stayed). They left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: the tasks, their expected clauses and scripted plans are the `tasks.json` of each group folder under [`experiments/benchmark/`](../../../experiments/benchmark/), with the bundles in `bundles/` and the run lists in `runs*.yaml`; the training settings are the files in [`experiments/benchmark/configs/`](../../../experiments/benchmark/configs/); the scripted-plan check and the early-end rule are in [`app/src/benchmark/plan_check.py`](../../../app/src/benchmark/plan_check.py) and [`app/src/benchmark/early_end.py`](../../../app/src/benchmark/early_end.py), and the judge in [`app/src/benchmark/declare_judge.py`](../../../app/src/benchmark/declare_judge.py). Evidence entries: [`docs/paper/card-list/`](../card-list/) (every task named in the thesis, with its text), [`docs/paper/s4-card-set/`](../s4-card-set/), [`docs/paper/plan-check-validation/`](../plan-check-validation/), [`docs/paper/idle-passable-tasks/`](../idle-passable-tasks/) and [`docs/paper/benchmark-coverage/`](../benchmark-coverage/).

# Evaluation details

Chapter 5 presents each experiment and each measure of the evaluation in short. This appendix holds the detail behind them: one whole task, the environments of the benchmark and how the 60 trained tasks come from it, the setting of each group, and the exact rules of the measures. Its three sections follow the three sections of that chapter.

## The benchmark tasks

A task is easiest to understand whole. Table D.1 shows one task from the templates group, with the RM that FARM built for it in the generation experiment. Its scripted plans, like those of every task, are made of commands such as going to the key or picking it up. A command may find an object or call a fixed scripted policy of the environment, so the actions a plan takes depend on the layout and on environment events.

**Table D.1. One task of the templates group and its RM.** A task holds its text, the answers accepted for it and its scripted plans. This task of the templates group is copied from its task file. The last row adds the RM that FARM built for it in the generation experiment, with its states and one arrow per pair of states with its reward.

| Part of the task | Content |
|---|---|
| ID | `tpl-existence-1-goal`, templates group |
| Environment | MiniGrid DoorKey 8x8 |
| Text | *Pick up the key, then reach the goal.* |
| Goal | Yes |
| Expected clauses | Precedence(`has_key`, `at_goal`), hard: (¬ `at_goal` U `has_key`) ∨ G ¬ `at_goal` <br>Existence(`at_goal`), hard: F `at_goal` |
| Other accepted answer | The expected clauses plus Existence(`has_key`), all hard: F `has_key` |
| Other variations | Three, such as "Grab the key first, then make your way to the goal." |
| Scripted plans | One that solves the task: pick up the key, open the door, go to the goal. Two wrong ones that break Existence(`at_goal`): "Takes the key and opens the door, then waits and never reaches the goal." and "Never takes the key and never reaches the goal." |
| RM | Built by FARM in the generation experiment, from the expected clauses. States u0 (initial), u1, u2 (the well) and u3 (final): <br>u0 → u1, key picked up, goal not reached: +1 <br>u0 → u2, goal reached without the key: -10 <br>u0 → u3, goal reached with the key: +12 <br>u1 → u3, goal reached: +11 |

The task's environment is one of the four levels of the base group. These levels are taken from the tasks of ARM-FM in MiniGrid, and each asks for a list of steps:

- **DoorKey** 8x8, the environment of FARM's running examples. The agent takes a key, unlocks a door and reaches the goal.
- **UnlockPickup**. The agent takes the key, unlocks the door and picks up a box in the other room.
- **BlockedUnlockPickup**. As in UnlockPickup, but a ball blocks the door and has to be moved first.
- **KeyCorridor** S4R3[^1]. The agent explores the side rooms of a corridor to find the key of a locked room, then opens that room and picks up the object inside.

The other groups reuse these levels or bring the environments presented in Section 5.1. The pilot group runs DoorKey and UnlockPickup on one fixed layout, and the complex group runs KeyCorridor S4R3, BlockedUnlockPickup and the service room. The forced-start levels start with a step already done, such as the key already held. In the shop, the agent can take orders, cook at the stove, serve at the counter, pick up fallen food and toggle a siren. Two environments run on timings of their own. In the box-carry group, the agent holds a box that falls by itself at a random step from 2 to 8. In the zombie lanes, the zombies walk one cell every three steps, the agent kills a zombie by moving onto it, and the tasks are about the zombies it kills or lets through.

A task with several accepted answers lists the expected clauses first, and a separate check asks whether the Generator favours that answer. It compares how often the Generator picks the first-listed answer with a choice at random among the task's accepted answers (Appendix E.2).

The 60 tasks of the training experiment come from the 126 tasks of the task files in six ways:

- **Tasks left out.** Of the 18 tasks that are never trained because an idle agent keeps their hard rules, 17 are template tasks and one is a complex task.
- **Template tasks.** The templates group holds variants of the eight Declare templates as hard or soft rules, with or without a goal; some train and others are checked only as RMs. Each of the 28 trained template tasks takes one of the eight Declare templates of Table 3.1, as a hard or a soft rule, and tests that it becomes an RM an agent can learn from.
- **Complex tasks.** The complex group tests a long sequence, rules alone, a goal with one or several rules, and rules that react to environment events. It trains five of its six tasks: a long sequence, a goal with one rule, a goal with several rules, and two tasks whose rules react to events in the service room.
- **Pilot tasks.** The two pilot tasks train two base tasks again, on one fixed layout and with a smaller budget.
- **Repeated shop tasks.** Five shop tasks train a second time, with the environment's reward added (Section 5.3.1).
- **Step-by-step tasks.** Six use the text of the ARM-FM paper, the four base tasks and the two pilot tasks that repeat two of them. Five more tasks are of the same kind, and together they give the 11 step-by-step tasks.

Just as some tasks repeat another, some tasks share an RM. A task that reuses another task's RM can still train. For example, two tasks of the box-carry group train on the RM of another task in a changed version of its environment. The five repeated shop tasks also train on the RMs of the shop tasks they repeat. In all, seven tasks train on an RM built for another task, the two box-carry tasks and the five repeated shop tasks, so the 60 tasks run on 53 FARM RMs.

## Empirical evaluation in a real environment

The training experiment of Section 5.3 depends on a rebuilt baseline, on the setting of each group and on rules that the chapter gives in short. This section completes each of them.

From the first author's repository, the rebuilt ARM-FM takes the prompts and RMs of the MiniGrid tasks. Among the parts that neither the repository nor the paper's appendices document, the reconstruction covers how the later rounds of the Generator and the Critic are framed.

The groups differ in their setting, and Table D.2 lists them. In most groups, the agent of FARM and ARM-FM sees its current RM state as a text embedding of the state's description, as in ARM-FM (Section 2.1.2). In every judged episode, the agent takes its most likely action at every step. The pilot tasks, for example, play one judged episode, because on their one fixed layout every judged episode would be the same. The PPO values behind the first setting, such as its learning rate, are listed in Table C.1, in Appendix C.12.1.

**Table D.2.** The training setting of each group. Most tasks share the first setting. The pilot tasks train for fewer steps, and the shop tasks have a setting of their own.

| Groups | Steps | Runs | Judged episodes | Discount; state input | Note |
|---|---|---|---|---|---|
| Base, complex, templates, box-carry, forcing and forced start (47 tasks) | 1.5M | 3 | 100 | 0.99; text embedding | All three methods |
| Pilot (2 tasks) | 0.5M | 2 | 1 | 0.99; text embedding | One fixed layout |
| Shop (11 tasks) | shop setting; values in `experiments/benchmark/configs/` |  |  |  |  |

A judged episode that the method's RM ends too early fails, whatever the rules say. Too early means that the RM ends the episode in a final state within max(1, ⌈0.1L⌉) actions, where L is the median length of the solving plan on the task's layouts, or 0 when there is none.

A run of a task with no goal and only soft rules passes when three things hold, per episode, against the idle agent:

- Its soft breaks and its soft rules left unmet are both no higher than the idle agent's;
- At least one of them is lower;
- The labels the judge reads change more often than the idle agent's, which shows that the agent acts.

Besides the learned count, each task reports two means over its runs, its judged success and its soft breaks per episode, and a shop task adds a third, its orders served per episode. The learned counts themselves are given over the 60 tasks and over four kinds of subset, in this order:

1. ARM-FM's own kind of task, the step-by-step tasks, against the 49 tasks of new kinds;
2. Whether the task has a goal, outside the shop and the step-by-step tasks;
3. Three kinds of task by what they ask: the step-by-step tasks, tasks with hard rules but no order of steps and no soft rule, and tasks with at least one soft rule;
4. Each group.

The comparison on the tasks of the ARM-FM paper goes beyond these 60 tasks, and Section 6.3.1 gives its results. The paper's tasks include UnlockToUnlock, a level outside the training experiment.

## Qualitative evaluation of the RMs

Some measures of the generation experiment in Section 5.2 rest on rules that the chapter only names, and this section gives them.

In the model review, the reviewer, Claude Opus 5.5, reads one sheet per RM, and each sheet shows three things:

- The RM's clauses beside the task's accepted answers;
- The results of the build checks and of the scripted-plan check;
- For every state, its role, its transitions, the clauses still owed there and its description.

From these, the reviewer gives each RM one of three verdicts, ok, unsure or anomaly.

The thinking-level study counts more strictly on a task that asks for steps in order. Clauses that also make an earlier step a goal of its own pass the task, but they are not counted as right.

In the scripted-plan check, each plan plays in the task's environment, with the method's own labelling function reading every step, and stops at the first final state, at the well or at its own end. An RM passes when:

- The solving plan does not enter the well and, when the RM has final states, ends in one;
- No plan written to break a hard clause reaches a final state;
- Every plan written to break only soft clauses is penalised;
- The RM does not end the episode before the agent acts.

A plan written to break only soft clauses counts as penalised when it receives a negative reward before it stops, or when it ends like the solving plan on its layout and is paid less in total. The total adds the rewards up without discount. For an RM with no final state, the check adds an idle plan, which only waits, and three more conditions:

- An idle plan that keeps every rule does not enter the well, and both it and the solving plan end with nothing owed;
- A wrong or idle plan that breaks a hard rule for good ends in the well;
- Every wrong plan pays less than the solving plan, both with and without discount.

[^1]: In MiniGrid's KeyCorridor names, S gives the room size and R the number of rows, so S6R3 is a larger layout than S4R3.
