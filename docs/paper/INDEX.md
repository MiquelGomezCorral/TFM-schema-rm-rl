# Index of the evidence entries

Every folder of `docs/paper/` is one evidence entry: a page, a check or a set of numbers that the thesis can quote. This index groups the entries by what a reader looks for. Each line gives the folder, what it shows in plain words, and the place in the thesis that it supports, if one is known. [`README.md`](README.md) keeps the full note of each entry, with its date and how to rerun it.

How to read it:

- An entry opens from disk. Most hold either an `index.html` page or a `README.md`. The folders `check/`, `evidence/` and `graphs/` hold the scripts, records and drawings behind it.
- Section, table and figure numbers of the main text are those of the thesis on 2026-12-03. An appendix section that left the thesis is given as a link to its note in [`thesis-appendix/`](thesis-appendix/). An appendix section that stays is named without a number.
- "Not cited by number" means that, as far as the files show, no section or table of the thesis names the entry. It is development evidence.
- The tasks, RMs and run lists these entries refer to are in [`experiments/benchmark/`](../../experiments/benchmark/). See [`experiments/README.md`](../../experiments/README.md) for which folder holds which experiment.

## The thesis appendix

- [`thesis-appendix/`](thesis-appendix/): the sections cut from the appendices on 2026-12-03, one Markdown note per section, with every sentence, number and table kept.

## Generation: are the RMs built and right?

- [`generation-table/`](generation-table/): for each group and method, how often each generation step was accepted and what it cost. Thesis: Section 6.1.1, Figure 6.1, and the note [`rms-built-and-rounds.md`](thesis-appendix/rms-built-and-rounds.md).
- [`reward-loops-and-rounds/`](reward-loops-and-rounds/): how many RMs needed a second round or more, and how many RMs hold a rewarding loop, on the frozen set of the final run. Thesis: Section 6.1, and the note [`rms-built-and-rounds.md`](thesis-appendix/rms-built-and-rounds.md).
- [`armfm-failure-kinds/`](armfm-failure-kinds/): the 114 ARM-FM RMs that were not built, sorted by the problem that stopped each in the scripted-plan check. Thesis: Table 6.1, and the note [`armfm-rms-not-built.md`](thesis-appendix/armfm-rms-not-built.md).
- [`armfm-shop-start-final/`](armfm-shop-start-final/): for the shop, ARM-FM makes the start state final in 21 of 22 RMs, so the episode would end before the agent moves. Thesis: Table 6.1, Section 6.4.3 (ARM-FM is left out of the shop).
- [`plan-check-validation/`](plan-check-validation/): whether the scripted-plan check passes right RMs and fails wrong ones, tried on 62 RMs of known quality. Thesis: Section 5.2.2, and the section "Qualitative evaluation of the RMs" of the Appendix Evaluation details (fuller text in [`evaluation-details.md`](thesis-appendix/evaluation-details.md)).
- [`wrong-clauses-at-max/`](wrong-clauses-at-max/): the 8 FARM RMs of the final run whose clauses differ from the task's answer, each from a sentence that a person can read the model's way. Thesis: Section 6.1.
- [`clause-choice/`](clause-choice/): which accepted answer the Generator writes when a task has several. The wording decides, not chance. Thesis: the note [`accepted-answers-choice.md`](thesis-appendix/accepted-answers-choice.md).
- [`attempt-counting/`](attempt-counting/): one counted attempt per candidate, the same in both methods. Thesis: the note [`retries-and-critic.md`](thesis-appendix/retries-and-critic.md).
- [`critic-outage-retry/`](critic-outage-retry/): a failed Critic request no longer multiplies the Generator requests. Thesis: the note [`retries-and-critic.md`](thesis-appendix/retries-and-critic.md).
- [`keyed-state-texts/`](keyed-state-texts/): each state's description now sits on its own state, not matched by position. Thesis: the note [`state-descriptions.md`](thesis-appendix/state-descriptions.md).
- [`state-embedding-similarity/`](state-embedding-similarity/): how close the embeddings of the states of one RM are, per method. Not cited by number.
- [`s6-generation-cost/`](s6-generation-cost/): model calls and seconds per RM of each method on three tasks, in the smoke test. Not cited by number.
- [`s6-cross-critic-caution/`](s6-cross-critic-caution/): FARM's Critic rejects the ARM-FM RMs because ARM-FM has no clause list. Not cited by number.
- [`li2-undeclared-reward-rows/`](li2-undeclared-reward-rows/): ARM-FM RMs that pay a self-loop never declared, which our parser rejects. Not cited by number.
- [`dev-reward-farming/`](dev-reward-farming/): ARM-FM runs of the development phase that collected reward through a loop instead of doing the task. Not cited by number.

## Language models and thinking levels

- [`level-benchmark-freeze/`](level-benchmark-freeze/): the share of right RMs at each thinking level for the default pair of models on the frozen code, 690 runs. The 46 texts are the `CASES` list of `check/level-bench.sh`. Thesis: Section 6.2, Table 6.5, Figure 6.3, and the note [`thinking-levels.md`](thesis-appendix/thinking-levels.md).
- [`other-llms-by-level/`](other-llms-by-level/): the same study for models of other providers and open-weight models, with their time per run. Thesis: Section 6.2, Table 6.5, Figures 6.3 and 6.4, and the note [`thinking-levels.md`](thesis-appendix/thinking-levels.md).
- [`model-comparison/`](model-comparison/): five pairs of Generator and Critic on the 46 texts, and where the wrong RMs come from. Thesis: Section 6.2.
- [`hidden-output-schema/`](hidden-output-schema/): why thinking cut the Generator's answers short, since the model never sees the JSON shape it must write. Not cited by number.
- [`opencode-streaming/`](opencode-streaming/): long answers at the highest thinking level now arrive, because replies are streamed. Not cited by number.

## Prompts, Critic clues and clause rules

- [`generator-prompt-loop/`](generator-prompt-loop/): the chain form that the Generator now writes for ordered tasks, found by iterating the prompt. Thesis: the note [`prompt-versions.md`](thesis-appendix/prompt-versions.md).
- [`until-prompt-fix/`](until-prompt-fix/): a prompt fix so that "until" stays an order at the highest thinking level. Thesis: the note [`prompt-versions.md`](thesis-appendix/prompt-versions.md).
- [`critic-clues/`](critic-clues/): three exact clues that the compiler computes and that help a small Critic. Thesis: Section 3.5, and the note [`prompt-versions.md`](thesis-appendix/prompt-versions.md).
- [`stated-order-rule/`](stated-order-rule/): an order that the task states must stay in the RM, and a list of facts is one Existence per fact. Thesis: the note [`generator-prompt.md`](thesis-appendix/generator-prompt.md).

## Compiler and RM construction

- [`mona-start-state-merge/`](mona-start-state-merge/): MONA's start state is merged into its idle successor, so the RM has one state fewer and the same rewards. Thesis: Section 3.3.2.
- [`clause-semantics/`](clause-semantics/): what the hard, soft and recurrent soft version of each of the eight templates means, with traces step by step. Thesis: Section 3.2.1, Table 3.1.
- [`template-machines/`](template-machines/): the eight templates compiled alone, hard and soft, 16 RMs with their formulas. Thesis: the Appendix on the eight templates.
- [`recurrent-soft-rules/`](recurrent-soft-rules/): which soft rules charge again at every new break, and why only those. Thesis: Section 3.3.2.
- [`rule-only-progress/`](rule-only-progress/): a progress reward for tasks made only of rules, simulated before any code change. Not cited by number.
- [`rule-only-rewards/`](rule-only-rewards/): the penalty that a rule waiting for an event charges, and that the agent can earn back. Thesis: Section 3.4.3.
- [`rule-only-example/`](rule-only-example/): a rule-only task end to end, with its formula and its two-state RM. Thesis: Section 3.4.3, Figure 3.8.
- [`pay-order-started/`](pay-order-started/): the pay-order check before training now counts a state as started only when it is closer to the goal. Not cited by number.
- [`s8-sequence-switch-table/`](s8-sequence-switch-table/): `ablate-rm` rebuilds an RM with one reward part off, and six label sequences show each switch changes only its own part. Not cited by number.
- [`reward-scale-tries/`](reward-scale-tries/): every reward size or scale changed to make an RM learn, with the task and a one-line result. Not cited by number.

## Environments and labeling checks

- [`environment-files/`](environment-files/): how an environment is described by two files, one with the facts and one with the implementation. Thesis: Section 3.2.2.
- [`s3-event-room/`](s3-event-room/): the small environment where events happen to the agent, checked with a scripted policy. Thesis: Section 5.1, Section 6.4.1.
- [`step1-previous-valuation/`](step1-previous-valuation/): a labeling rule that remembers the previous step crashed at step 1, and now starts with every proposition false. Not cited by number.
- [`preseeded-memory-probe/`](preseeded-memory-probe/): a first check passed because it pre-seeded the memory, which hid that crash. Not cited by number.
- [`key-found-clear-view/`](key-found-clear-view/): the reference labeling of `key_found` now needs a clear view of the key. Not cited by number.
- [`keycorridor-room-size/`](keycorridor-room-size/): the KeyCorridor labeling now reads the room, so it fits the 4x4 rooms used in the thesis. Not cited by number.

## The benchmark tasks and their checks

- [`s4-card-set/`](s4-card-set/): the benchmark tasks with their scripted plans, every solving plan judged a success and every wrong plan breaking exactly the clauses it names. Thesis: Section 5.1.
- [`card-list/`](card-list/): the script that writes the table of the task text of every task the thesis names. Thesis: Appendix "The tasks named in the thesis".
- [`card-verdict-counterexamples/`](card-verdict-counterexamples/): an independent review of the tasks by building counterexamples. Not cited by number.
- [`benchmark-coverage/`](benchmark-coverage/): which of the 32 rule shapes (8 templates, hard or soft, with or without a goal) the training really tests. Thesis: Section 5.1.
- [`idle-passable-tasks/`](idle-passable-tasks/): the 18 tasks with no goal that an agent which only waits passes, so none is trained. Thesis: Section 5.1.
- [`c2-f1-judge-columns/`](c2-f1-judge-columns/): a fix so that the judge columns of the suite table are filled. Not cited by number.
- [`response-card-unlockpickup/`](response-card-unlockpickup/): the Response task with a goal moved to UnlockPickup, a level that can be learned, where it is learned 9 of 9. Not cited by number.

## Training: do agents learn from the RMs?

- [`armfm-baseline-results/`](armfm-baseline-results/): FARM, ARM-FM and no RM on the tasks of the ARM-FM paper and on XLand-MiniGrid, with a figure for each test. Thesis: Section 6.3.1, Table 6.6, and the note [`armfm-paper-tasks.md`](thesis-appendix/armfm-paper-tasks.md), which holds the two figures.
- [`results-figures/`](results-figures/): the figures of the Results chapter and the MONA panel of Chapter 3, with their data and a preview at the thesis width. Thesis: Figures 6.1 to 6.5.
- [`soft-breaks-vs-idle/`](soft-breaks-vs-idle/): for the soft-rule tasks, the soft breaks per episode of FARM and no RM next to an agent that does not try. Thesis: the note [`soft-rules-per-task.md`](thesis-appendix/soft-rules-per-task.md).
- [`soft-break-quality/`](soft-break-quality/): how often the agent breaks a preference, with every break counted and not once per episode. Thesis: Section 5.3.2.
- [`x1-ppo-tune/`](x1-ppo-tune/): the choice of the PPO setting on the two pilot tasks. Thesis: the note [`models-and-settings.md`](thesis-appendix/models-and-settings.md), which holds the table of PPO settings.
- [`x2-dqn-crm/`](x2-dqn-crm/): a probe of DQN on 8 environments with counterfactual experience. Not cited by number.

## Reacting to events: the falling box

- [`fall-rate/`](fall-rate/): how often the next move can pick up a fallen box in each setup. Thesis: Section 6.4.1, Table 6.8, and the note [`box-carry-tasks.md`](thesis-appendix/box-carry-tasks.md).
- [`box-fall-odds/`](box-fall-odds/): the setups where 100%, 75%, 50% or 25% of the falls can be picked up on the next move, with FARM, ARM-FM and no RM. Thesis: Section 6.4.1, Table 6.8, and the note [`box-carry-tasks.md`](thesis-appendix/box-carry-tasks.md).
- [`box-chain-solver/`](box-chain-solver/): the solving plan of the falling-box tasks missed its own rule in 74 of 600 runs, and was fixed. Not cited by number.

## Reacting to events: the zombie lanes

The first part of the note [`thesis-appendix/zombie-lanes.md`](thesis-appendix/zombie-lanes.md) gives the settings, tasks, RMs, run lists and results of every version of the experiment, as the thesis reports it after the redesign of 2026-12-03. No entry below holds those results as far as the files show.

- [`lanes-spacing/`](lanes-spacing/): FARM against no RM with the lanes moved closer, and with the early end. Thesis: Section 6.4.2, Table 6.9, and the note [`zombie-lanes.md`](thesis-appendix/zombie-lanes.md).
- [`lanes-cacti/`](lanes-cacti/): the last version of the lanes, where a cactus stuns the agent, on three board sizes. Thesis: Section 6.4.2, Table 6.9, and the note [`zombie-lanes.md`](thesis-appendix/zombie-lanes.md).
- [`lanes-env-reward/`](lanes-env-reward/): the two soft-only lane tasks trained a second time with the environment's reward added to FARM's. Thesis: Section 6.4.2, and the note [`zombie-lanes.md`](thesis-appendix/zombie-lanes.md).
- [`zombie-garden-warm-start/`](zombie-garden-warm-start/): why PPO guards only the top lane under every plain setting tried. Thesis: Section 6.4.2.

## Reacting to events: the shop

- [`shop-two-jobs/`](shop-two-jobs/): four shop tasks, each a serving job plus one hard part, at four shop sizes, FARM against no RM. Thesis: Section 6.4.3, Table 6.11.
- [`shop-curriculum/`](shop-curriculum/): slips of food turned on later, and smaller floors. It holds a correction of 2026-12-03: the retrain, which the thesis reports, passes 2 of 12. Thesis: the note [`shop.md`](thesis-appendix/shop.md) (the paragraph on falling food from the start).
- [`shop-net-zero-pay/`](shop-net-zero-pay/): a served order nets about 0 in a FARM shop RM, so the return mostly counts what is still open at the end. Not cited by number.
- [`shop-promise-cost/`](shop-promise-cost/): every shop run that learned paid something for a promise still open when the step limit ran out. With that pay on, 12 of 12 runs served, and with it off, 0 of 12. Not cited by number.
