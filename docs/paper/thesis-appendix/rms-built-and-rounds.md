- Was: Appendix E.1, "RMs built and rounds taken" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The counts come from the `attempts.json` of every bundle under `experiments/benchmark/<group>/bundles/<method>/`. Evidence entries: [`docs/paper/generation-table/`](../generation-table/), [`docs/paper/reward-loops-and-rounds/`](../reward-loops-and-rounds/), [`docs/paper/attempt-counting/`](../attempt-counting/) and [`docs/paper/armfm-failure-kinds/`](../armfm-failure-kinds/).

# RMs built and rounds taken

Table E.1 counts the RMs each method built and the rounds they took, behind Section 6.1.1. A round is one Generator answer, an unreadable one included, in the RM phase or in the labelling phase (Section 5.2.1).

FARM's 265 RMs take 533 rounds of Generator and Critic, where the least possible is 530, one per phase. ARM-FM's 152 built RMs take 175 rounds of the RM phase and 153 of the labelling phase.

**Table E.1. RMs built and rounds taken.** FARM builds all but one of the RMs asked.

| Measure | Count |
|---|---|
| **FARM** |  |
| RMs asked | 266 |
| Built | 265 |
| &emsp;through both phases at the first round | 262 |
| &emsp;after a second round of the RM phase | 1 |
| &emsp;after a second round of the labelling phase | 2 |
| Mean rounds of the RM phase / of the labelling phase | 1.004 / 1.008 |
| **ARM-FM** |  |
| RMs asked | 266 |
| Built | 152 |
| &emsp;at the first try | 132 |
| &emsp;after further attempts (19 after a rejection by its Critic, 1 after an invalid first output) | 20 |
| Mean rounds of the RM phase / of the labelling phase | 1.151 / 1.007 |
| Failed, all at the scripted-plan check | 114 |
