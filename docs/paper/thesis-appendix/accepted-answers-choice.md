- Was: Appendix E.2, "How the Generator chooses among accepted answers" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The accepted answers of a task are the `expect` and `also_ok` fields of its entry in the group's `tasks.json` under [`experiments/benchmark/`](../../../experiments/benchmark/). Evidence entries: [`docs/paper/clause-choice/`](../clause-choice/), [`docs/paper/level-benchmark-freeze/`](../level-benchmark-freeze/) and [`docs/paper/generation-table/`](../generation-table/).

# How the Generator chooses among accepted answers

A task may accept several answers. Table E.2 measures which one the Generator picks. Its rows count three sets of runs from the thinking-level study and the generation experiment:

- **Thinking-level study**: the runs of the default pair in the study (Appendix E.4) on its 11 tasks with several accepted answers, three runs per task and level.
- **Ordered tasks of the generation experiment**: FARM's 12 RMs of the 6 ordered tasks among the 15 tasks of Section 6.1.4, one per variation.
- **Not-both and order tasks of the generation experiment**: FARM's 24 RMs of the other 9 tasks, one for each of their 24 variations. Five of these tasks have four variations and four have their text only.

A run is right when its final clauses match an accepted answer of its task, as Section 5.2.2 defines it, with a stricter rule for ordered tasks. An ordered task is in the chain form when it is written as the Existence of its last step plus one Precedence for each pair of steps in a row (Appendix C). In the first row, a cell is one task at one thinking level with its three runs, and only the cells with at least two right runs count. The row on tasks whose answer changes counts the not-both and order tasks with four variations, each variation run once.

Two points qualify the table. First, as a baseline for the first row, two right runs would agree by chance in about 27% of the cells, assuming two accepted answers. The study also shows that, from low to max, the thinking level does not change the pick.

Second, random choice among the accepted answers gives 48% of the RMs of the 15 tasks, since one of the tasks accepts three answers. The one-half bar is therefore the slightly stricter test.

**Table E.2. How the Generator chooses among accepted answers.** Right runs of one variation almost always give one answer. Ordered tasks take the chain form. The first-listed answer is chosen in more than half of the RMs. The last column gives the 95% confidence interval of each share.

| Measure | Runs | Count | Share | 95% interval |
|---|---|---|---|---|
| **Same answer in repeated runs** |  |  |  |  |
| Cells whose right runs choose one answer | thinking-level study | 51 of 52 | 98% | 90% to 100% |
| **Ordered tasks in the chain form** |  |  |  |  |
| RMs in the chain form, 6 ordered tasks | generation experiment | 12 of 12 | 100% | 76% to 100% |
| Right runs in the chain form, ordered tasks | thinking-level study | 137 of 138 | 99% | 96% to 100% |
| **Answers on the not-both and order tasks** |  |  |  |  |
| Tasks whose answer changes between variations | generation experiment | 5 of 5 | 100% | 57% to 100% |
| RMs that take an alternative answer | generation experiment | 8 of 24 | 33% | 18% to 53% |
| **First-listed answer chosen** |  |  |  |  |
| RMs of the 15 tasks | generation experiment | 24 of 36 | 67% | 50% to 80% |
