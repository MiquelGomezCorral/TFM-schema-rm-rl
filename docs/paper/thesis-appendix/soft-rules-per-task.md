- Was: Appendix E.8, "Soft rules per task" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: Evidence entries: [`docs/paper/soft-breaks-vs-idle/`](../soft-breaks-vs-idle/) (the counts per task, FARM, no RM and the idle agent), [`docs/paper/soft-break-quality/`](../soft-break-quality/) (how a soft break is counted) and [`docs/paper/recurrent-soft-rules/`](../recurrent-soft-rules/) (which soft rules are re-armed).

# Soft rules per task

Section 6.3, *Soft rules*, counts the soft rules on the 20 tasks that have them, and this section gives the 15 outside the zombie lanes. Table E.7 gives its two measures on each of these tasks and for each method, the soft breaks per judged episode and the soft rules left unmet when the episode ends.

**Table E.7. Soft rules on the soft-rule tasks.** On no task here do FARM's agents leave more soft rules unmet than training with no RM. Each value is the mean over the three runs, on judged episodes only. A ○ after a value marks a method that trained on the task and did not learn it, and -- an ARM-FM RM not built (Table 6.1). On the four tasks with only soft rules, the idle agent breaks one rule on `tpl-chain-response-soft-1-nogoal` and leaves one unmet on the other three.

| Task | Soft breaks per episode / FARM | Soft breaks per episode / ARM-FM | Soft breaks per episode / no RM | Soft rules left unmet per episode / FARM | Soft rules left unmet per episode / ARM-FM | Soft rules left unmet per episode / no RM |
|---|---|---|---|---|---|---|
| **Only soft rules** |  |  |  |  |  |  |
| `keygift-soft` | 0 | -- | 0 | 0 | -- | 0 |
| `tpl-chain-response-soft-1-nogoal` | 0 | 0 | 0 | 0 | 0 | 0 |
| `tpl-existence-soft-1-nogoal` | 0 | -- | 0 ○ | 0 | -- | 1.00 ○ |
| `tpl-responded-existence-soft-1-nogoal` | 0 | -- | 0 ○ | 0 | -- | 1.00 ○ |
| **With a goal** |  |  |  |  |  |  |
| `tpl-precedence-soft-1-goal` | 1.91 ○ | 0 | 1.92 ○ | 0 ○ | 0 | 0 ○ |
| `tpl-precedence-soft-2-goal` | 1.00 | 0.67 | 1.00 | 0 | 0 | 0 |
| `tpl-not-co-existence-soft-1-goal` | 0 ○ | 0.003 | 0 ○ | 0 ○ | 0 | 0 ○ |
| `tpl-absence-soft-1-goal` | 0 ○ | 0 | 0 ○ | 0 ○ | 0 | 0 ○ |
| `cx-goal-one-rule` | 0 ○ | 0 | 0 ○ | 0 ○ | 0 | 0 ○ |
| `cx-goal-many-rules` | 0 | -- | 0 ○ | 0 | -- | 0.003 ○ |
| `tpl-existence-soft-1-goal` | 0 | 0 | 0 | 0 | 0.67 | 1.00 |
| `tpl-existence-two-soft-1-goal` | 0 | 0 | 0 | 0 | 0 | 1.00 |
| `tpl-responded-existence-soft-1-goal` | 0 | -- | 0 | 0.67 | -- | 1.00 |
| `tpl-response-soft-1-goal` | 0 | -- | 0 | 0 | -- | 1.00 |
| `tpl-chain-response-soft-1-goal` | 0 | -- | 0 | 0 | -- | 0 |

On `tpl-precedence-soft-1-goal`, which neither FARM nor training with no RM learns, the whole count of each, 1.91 and 1.92, comes from one judged episode of the 300 that breaks the rule 574 times (575 with no RM), and no other episode breaks a soft rule.
