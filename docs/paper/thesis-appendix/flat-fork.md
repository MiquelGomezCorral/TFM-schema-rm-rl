- Was: Appendix C.3, "FL-AT" (Implementation details). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The fork is the folder [`dependencies/Flat/`](../../../dependencies/Flat/), installed editable through `requirements.txt`. Evidence entries: [`docs/paper/mona-start-state-merge/`](../mona-start-state-merge/) and [`docs/paper/results-figures/`](../results-figures/) (the corrected MONA panel).

# FL-AT

Steps 2.1 and 2.3 run on FL-AT. FARM uses it through a fork (https://github.com/MiquelGomezCorral/Flat) of https://github.com/Jamidd/Flat (Middleton, 2019), which makes four main changes. The last two are the ones that Sections 3.3.2 and 3.3.3 present:

- MONA runs in a subprocess with temporary files, where the original wrote a file in the working folder through `os.system`. Its output is parsed strictly, so an automaton that repeats a guard out of one state stops the build with an error.
- Proposition names are renamed with regular expressions, where the original split strings and evaluated labels.
- MONA's first state is removed when it is redundant.
- The state tuples of the intersection are exported, so that each intersection state tells which state every clause is in.

## Reference

- Middleton, J. (2019). Flat. <https://github.com/Jamidd/Flat>.
