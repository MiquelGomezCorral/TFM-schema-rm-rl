- Was: Appendix C.1, "Contributions" (Implementation details). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The code of these additions is in [`app/src/compiler/`](../../../app/src/compiler/) (`rm_refinement.py`: final states, the well, rewards, folding, minimisation and the loop check; `critic_clues.py`: the Critic's clues; `rm_format.py`: the RM format), [`app/src/arm_fm/pay_order.py`](../../../app/src/arm_fm/pay_order.py) (the order check) and [`app/src/prompts/compiler-rm/`](../../../app/src/prompts/compiler-rm/) (the prompts). Evidence entries: [`docs/paper/mona-start-state-merge/`](../mona-start-state-merge/), [`docs/paper/recurrent-soft-rules/`](../recurrent-soft-rules/), [`docs/paper/critic-clues/`](../critic-clues/) and [`docs/paper/pay-order-started/`](../pay-order-started/).

# Contributions

FARM makes fourteen additions to the tools it builds on, IBM NL2LTL, FL-AT and MONA, and to the generation step of ARM-FM:

- **Prompt**: it offers all eight Declare templates, with the meaning, kind and formula of each. It serves any environment, because the propositions and their meaning come from the environment description (Section 3.2).
- **Restricted answer**: each clause is a template, its propositions, a priority and one plain sentence. Only the first three reach the compiler, so tasks of one schema should get RMs of one shape (Section 3.2).
- **Priority**: each clause is hard or soft, as the preference cues of the task set it. IBM's templates have no such priority (Section 3.2).
- **FL-AT fork**: it drops MONA's first state only when it is redundant, and it returns the state of every clause in each intersection state (Sections 3.3.2 and 3.3.3).
- **Final states and well**: the hard clauses set the final states and one well, in place of the accepting states and the rewards of FL-AT (Section 3.4).
- **Rewards**: they count the events still owed. A step closer pays, a new thing to do costs, and reaching the final state pays +10 (Section 3.4).
- **Re-arming and folding**: soft rules are re-armed, so that every new break is penalised, and soft Absence clauses are folded and add no state to the RM (Section 3.3.2).
- **Hard-break price**: a hard break costs more than breaking soft rules at every step up to the step limit. This price applies when the task has a soft clause (Section 3.4.3).
- **Merge and minimisation**: MONA's start state is merged with its idle successor, and the RM is minimised once its rewards are set (Sections 3.3.2 and 3.4).
- **Loop check**: it refuses any RM with a loop whose rewards add up to more than zero (Section 3.4).
- **Order check**: it checks that an RM pays the five episodes in order, from *finished* to *hard break*, when FARM prepares it for training (Section 3.4).
- **Critic**: it reviews the clauses, not the RM text, and never edits the RM. Its model must differ from the Generator's (Section 3.5).
- **Compiler clues**: the Critic gets each rule in plain words, the hard clauses that the others imply, and the events that every way to finish includes (Section 3.5).
- **RM format**: ARM-FM's format is extended with explicit final and rejecting states and one event expression per transition (Section 3.6).
