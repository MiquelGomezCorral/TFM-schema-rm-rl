- Was: Appendix E.3, "Prompt versions before and after" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: Evidence entries: [`docs/paper/generator-prompt-loop/`](../generator-prompt-loop/) (the twelve prompt versions, 2,430 runs) and [`docs/paper/critic-clues/`](../critic-clues/) (the compiler clues).

# Prompt versions before and after

Two changes made during development are measured here: the versions of the Generator prompt, and the compiler clues added to the Critic.

The Generator prompt went through twelve versions, v0 to v11, measured over 2,430 runs on the tuning set. From the first version to the last, the share of ordered tasks written in the chain form rises from 52% (22 of 42, 95% confidence interval 38% to 67%) to 81% (68 of 84, 71% to 88%). That is short of the 90% set as its target. Over the same versions, wrong RMs fall from 14% (18 of 126 runs, 9% to 22%) to 12% (31 of 252, 9% to 17%).

Adding the compiler clues to the Critic raises the share of labelled defects that the Critic flags at its first call from 30% (12 of 41 on average, 95% confidence interval 25% to 36%) to 56% (23 of 41, 41% to 70%). The measure covers 38 items: 28 wrong clause sets holding 41 defects, and 10 right ones. Both roles ran with no thinking. Without the clues each item ran six times, and the count is the average of one run. Through the full loop of Generator and Critic on 46 tasks, right RMs rise from 77% (35.5 of 46 on average, 72% to 82%) to 85% (39 of 46, 72% to 92%), again averaged over six runs without the clues and from one run with them.

By a rule of thumb, a move of less than about 10 points in the chain-form share counts here as noise. For example, one prompt version scored 75.0% and, run again an hour later, 70.2% (63 and 59 of 84). Two other versions differ by 12 points. The changes in wrong RMs, and in right RMs through the full loop, are other measures and were not repeated.
