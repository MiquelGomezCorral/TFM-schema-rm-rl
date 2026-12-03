# Thesis appendix sections that left the thesis

On 2026-12-03 the appendices of the thesis were cut from about 45 pages to about 20. This folder keeps the text of the sections that were removed, one Markdown file per section, so that nothing is lost and each one can be linked from the thesis.

Each file is a faithful conversion of the section from the thesis as it stood that day. Every sentence, number and table is kept. Three things change in the conversion:

- LaTeX tables become Markdown tables. A header with two or three levels is written as one row, with the levels joined by " / ". A blank first cell is filled with the label above it, and a horizontal line inside a table body is written as a row "Below the line", which happens once, in Table E.12, whose caption refers to it.
- References are written as the numbers that the thesis printed that day, for example "Section 6.3.2", "Table 5.2" or "Appendix E.4". These numbers are those of the thesis before the cut and do not follow the thesis after it. The same holds for the labels in parentheses in the lists below, such as (C.1) or (E.10): they are the former labels of the sections.
- Symbols of the tables are written as characters: ● learned, ○ trained and not learned, -- not built or not trained, ✓ and ✗ as the caption of each table says.

Each file starts with two lines. The first names the appendix section it was. The second says where its data, scripts and pages live in the repository.

One note differs. [`zombie-lanes.md`](zombie-lanes.md) starts with a new part, "The lanes experiment as the thesis reports it", written on 2026-12-03 after the lanes experiment was redesigned. The thesis links this note for the settings of every version. The converted appendix section follows under the heading "The first design".

The task names, RMs and results that these notes mention come from `experiments/benchmark/` (tasks, bundles and run lists) and `docs/paper/` (evidence entries). The heavy output of the runs is in `outputs/runs/`, which Git ignores. See [`../INDEX.md`](../INDEX.md) for the evidence entries and [`../../../experiments/README.md`](../../../experiments/README.md) for the experiments.

## Implementation details (thesis Appendix C)

- [`contributions.md`](contributions.md): the fourteen additions of FARM to the tools it builds on (C.1).
- [`flat-fork.md`](flat-fork.md): the four changes of the FL-AT fork (C.3).
- [`flat-discarded-features.md`](flat-discarded-features.md): why FARM drops FL-AT's rewards and final states, with the figure described in one sentence (C.4).
- [`generator-prompt.md`](generator-prompt.md): the parts of the Generator prompt and its rules for soft clauses and lone steps (C.5).
- [`retries-and-critic.md`](retries-and-critic.md): what uses an attempt and what does not, and the limits on retries (C.8).
- [`state-descriptions.md`](state-descriptions.md): how the tagger writes one description per state (C.9).
- [`rm-format.md`](rm-format.md): the four points where FARM's RM format differs from ARM-FM's (C.10).
- [`drawing-the-rms.md`](drawing-the-rms.md): how arrows are coloured in the RM drawings (C.11).
- [`models-and-settings.md`](models-and-settings.md): default models, commits of the final run and the PPO training settings table (C.12).

## Evaluation details (thesis Appendix D)

- [`evaluation-details.md`](evaluation-details.md): one whole task, the environments and groups of the benchmark, how the 60 trained tasks come from the 126, the training setting of each group, and the exact rules of the model review and the scripted-plan check (D.1 to D.3).

## Supporting results (thesis Appendix E)

The appendix opened with this sentence: "This appendix holds the counts and tables behind Chapter 6. Among them are the two analyses that Chapter 5 points to, on the choice among accepted answers and on the prompt versions."

- [`rms-built-and-rounds.md`](rms-built-and-rounds.md): how many RMs each method built and how many rounds they took (E.1).
- [`accepted-answers-choice.md`](accepted-answers-choice.md): which accepted answer the Generator picks (E.2).
- [`prompt-versions.md`](prompt-versions.md): the twelve prompt versions and the compiler clues, before and after (E.3).
- [`thinking-levels.md`](thinking-levels.md): share of right RMs per model and thinking level (E.4).
- [`tasks-naming-every-step.md`](tasks-naming-every-step.md): the two tasks that name every step of the BlockedUnlockPickup level (E.5).
- [`box-carry-tasks.md`](box-carry-tasks.md): the box-carry tasks, the falling-box setups and their runs (E.6).
- [`armfm-rms-not-built.md`](armfm-rms-not-built.md): one example for each problem that kept an ARM-FM RM from being built (E.7).
- [`soft-rules-per-task.md`](soft-rules-per-task.md): soft breaks and unmet soft rules on the 15 soft-rule tasks outside the zombie lanes (E.8).
- [`armfm-paper-tasks.md`](armfm-paper-tasks.md): the ARM-FM paper's own tasks, the two ablations and the per-task results with their two figures (E.9).
- [`zombie-lanes.md`](zombie-lanes.md): the environment versions, tasks, RMs, run lists and results of the zombie lanes as the thesis reports them, then the first design: settings, results and clauses of the zombie-lane tasks (E.10).
- [`shop.md`](shop.md): the shop tasks, their clauses, run by run results, settings and side tests (E.11).

## Running examples (thesis Appendix F)

- [`running-examples-rm-texts.md`](running-examples-rm-texts.md): the text of the RM of the dropped key and of the careful key, which the thesis now only draws.

## Development process and AI usage (thesis Appendix B)

- [`development-tools.md`](development-tools.md): the task settings page and the RM viewer in detail, with their screenshots. The thesis now gives both one paragraph.
