# Shop ground-up: hand-built and rescaled shop RMs

This folder holds side tests on the RMs of the shop. They are copies of generated RMs, hand-written RMs, and copies whose rewards were rescaled or reshaped, each trained and judged on a shop task. `MACHINES.md` says "machine" where the thesis says RM.

It is not used by the thesis as far as the files show. Three evidence entries name its bundles in their records: [`docs/paper/shop-promise-cost/`](../../../docs/paper/shop-promise-cost/), [`docs/paper/pay-order-started/`](../../../docs/paper/pay-order-started/) and [`docs/paper/generator-prompt-loop/`](../../../docs/paper/generator-prompt-loop/).

## What is here

- `MACHINES.md`: the table of the 24 bundles, with the source of each one, its states, its clauses or hand text, and the checks it passed.
- `bundles/<name>/`: the 24 bundles, each complete enough to train. The names give the step of the shop they serve (`step2-...`, `step3-...`) and what was changed (`-x10` for rewards times ten, `-ladder`, `-done`, `-pot`).
- `runs/cards/`: the two shop tasks the runs were judged on, `shop-order-deliver` and `shop-serve-only`.
- `runs/configs/`: the 64 run settings, named `sgu-<round>-<bundle>-...-s<n>.yaml` for run n.
- `runs/judge.py`: judges the finished runs on their own task and prints a summary table.

The heavy output of the runs goes to `outputs/runs/`, which Git ignores.
