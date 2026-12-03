- Was: Appendix E.7, "Examples of ARM-FM's RMs not built" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The 114 RMs that were not built are sorted in [`docs/paper/armfm-failure-kinds/`](../armfm-failure-kinds/). The generation records of every ARM-FM attempt are the `attempts.json` and `raw_responses.json` of each bundle under `experiments/benchmark/<group>/bundles/arm-fm/`. Related entries: [`docs/paper/armfm-shop-start-final/`](../armfm-shop-start-final/) and [`docs/paper/li2-undeclared-reward-rows/`](../li2-undeclared-reward-rows/).

# Examples of ARM-FM's RMs not built

Table 6.1 sorts the 114 RMs that ARM-FM did not build by the first problem the scripted-plan check finds. This section gives one task for each problem and what goes wrong on its RM. Appendix D.4 gives the text of each task.

- **The start state is final.** On `keygift-hard`, every episode ends at step 0.
- **Breaking a soft rule costs nothing.** On `tpl-chain-response-soft-1-goal`, a plan that breaks the soft rule loses nothing for it.
- **Breaking a hard rule reaches a final state.** On `tpl-chain-response-2-nogoal-carry`, a plan that waits nine moves after the fall before picking the box up reaches the final state at step 21.
- **The solving plan ends in no final state.** On `tpl-responded-existence-1-nogoal-forced~p1`, the solving plan ends in u1.
- **The labelling function crashes.** On `tpl-precedence-1-goal~p3`, an assertion fails in the code of its labelling function.
