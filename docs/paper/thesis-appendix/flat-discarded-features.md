- Was: Appendix C.4, "Discarded features of FL-AT's intersection" (Implementation details). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The figure is drawn by [`paper/images/farm/product-ex3.tex`](../../../paper/images/farm/product-ex3.tex); the rewards and final states that replace FL-AT's are built in [`app/src/compiler/rm_refinement.py`](../../../app/src/compiler/rm_refinement.py). Evidence entries with rewards traced step by step: [`docs/paper/clause-semantics/`](../clause-semantics/) and [`docs/paper/template-machines/`](../template-machines/).

# Discarded features of FL-AT's intersection

FL-AT sets the rewards of the intersection and marks its final states. FARM replaces both, because **neither does what FARM needs** (Section 3.4.1). Figure C.1 shows it on the *careful key*: p1 is the start, p2 is entered when the key is lost, p3 is the goal reached without ever losing the key, and p4 is the goal reached after losing it.

*Figure C.1, not reproduced here.* It draws the intersection of the careful key as FL-AT builds it, with each edge labelled propositions / reward and a double circle on p3, the only state that FL-AT marks as final. Its source is `paper/images/farm/product-ex3.tex`.

**Rewards.** FL-AT pays each edge **one unit for every clause that is satisfied after the step**. FARM cannot use these rewards, for three reasons.

1. **Waiting is paid.** A clause pays at every step in which it is satisfied, not once. In p1 the Absence is satisfied while the key is not lost, so every step in which nothing happens pays 1. Waiting until the step limit then pays more than reaching the goal, which pays 2 and ends the episode. Such a reward is not potential-based shaping, so it can change which behaviour is best (Ng, Harada and Russell, 1999). FARM pays only for progress, so going round a loop never pays (Section 3.4.3).
2. **Progress is not paid.** A clause pays only once it is satisfied, so the steps that bring it closer pay nothing. In the *sequence* example, taking the key pays the same as a step in which nothing happens, because no clause becomes satisfied with it. FARM pays +1 for each step of progress.
3. **A break has no price.** A broken clause just stops paying its unit. Losing the key leads to p2, which pays nothing until the goal, so losing it early costs more than losing it late. A broken hard rule costs the same as a broken preference, and the episode goes on after it. FARM gives each break its own price, paid when it happens, and ends the episode when the task can no longer be completed.

**Final states.** FL-AT marks as final the states entered with the largest reward, that is, the states in which **every clause is satisfied**. FARM cannot use these final states, for two reasons.

1. **Hard and soft clauses are not told apart.** If every hard clause is satisfied but a soft one is not, the state is not final, so the episode does not finish. In the *careful key*, p4 is the goal reached after losing the key. The task is done, but p4 is not final, because the preference is broken. A soft clause is only a preference, so it must not stop the task from finishing.
2. **A rule is satisfied before anything is done.** A rule is satisfied while nothing happens (Section 3.4.2), so a task made only of rules would finish at its first step.

In FARM, a state is final when **every hard clause is satisfied**, and only a task with a hard goal has one (Section 3.4.2).

## Reference

- Ng, A. Y., Harada, D. and Russell, S. (1999). Policy invariance under reward transformations: theory and application to reward shaping. International Conference on Machine Learning, 278-287.
