- Was: Appendix E.5, "Tasks that name every step" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The two tasks are in [`base/tasks.json`](../../../experiments/benchmark/base/tasks.json) and [`templates/tasks.json`](../../../experiments/benchmark/templates/tasks.json), with their bundles under `bundles/` and their run lists in `base/runs.yaml` and `templates/runs.yaml`. The judged runs behind the marks are written to `outputs/runs/`, which Git ignores; as far as the files show, the repository holds only the totals of the 60 trained tasks, in [`docs/paper/results-figures/`](../results-figures/) (`data/learned.csv`), not a table per task.

# Tasks that name every step

On the BlockedUnlockPickup level the agent moves a ball out of the way, takes a key, unlocks a door and picks up a box. Two tasks on this level name all four steps (Table E.4). FARM's RM pays every step on them, and its agents learn both tasks.

This fits the reading that Section 6.3.3 gives of the seven tasks that only ARM-FM learns. They name one or two of the three steps before the box, never all three, so on them FARM's RM leaves little reward before the box. No run rewords one of those tasks to test the reading. On one of them, `tpl-not-co-existence-soft-1-goal`, ARM-FM's judged success on the three runs is 0.95, 0.97 and 0.91.

The seven tasks are `cx-goal-one-rule`, `tpl-absence-1-goal`, `tpl-absence-soft-1-goal`, `tpl-not-co-existence-1-goal`, `tpl-not-co-existence-soft-1-goal`, `tpl-precedence-soft-1-goal` and `tpl-responded-existence-2-goal`. On `cx-goal-one-rule`, `tpl-precedence-soft-1-goal` and `tpl-responded-existence-2-goal`, FARM's RM pays one step before the box. On the two absence tasks and the two not-both tasks, the key and the door appear only inside a rule, and FARM's RM gives no reward before the box, only a negative reward for breaking the rule.

**Table E.4. Tasks that name every step.** FARM learns both BlockedUnlockPickup tasks that name every step. Under *Learned*, ● marks a task learned, ○ a task trained and not learned, and -- an RM not built (Table 6.1). The clauses and RMs of both tasks are in the bundles under `experiments/benchmark/{base,templates}/bundles/`, and the clauses' LTLf in Table 3.1.

| Task | Learned / FARM | Learned / ARM-FM | Learned / no RM |
|---|---|---|---|
| `base-blocked-unlock-pickup` | ● | ● | ○ |
| `tpl-precedence-1-goal` | ● | -- | ○ |
