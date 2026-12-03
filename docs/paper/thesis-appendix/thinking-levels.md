- Was: Appendix E.4, "Thinking level, values per model and level" (Supporting results). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: Evidence entries: [`docs/paper/level-benchmark-freeze/`](../level-benchmark-freeze/) (the default pair, 690 runs), [`docs/paper/other-llms-by-level/`](../other-llms-by-level/) (every other model, one row per model and level in `data/levels.csv`) and [`docs/paper/model-comparison/`](../model-comparison/) (the first comparison of model pairs).

# Thinking level, values per model and level

Section 6.2 sets the default pair beside Haiku 5.5, GPT-6 Luna and eight open-weight models, and Table 6.5 gives the count of right RMs and the median time of a run for each model and thinking level. Table E.3 gives the share of right RMs of each, with its 95% confidence interval.

**Table E.3. Share of right RMs per model and level.** The models called through a provider or run on the cluster reach 91% to 100% right RMs at their best level, and those on the PC 5% to 80% at their best level. Each cell gives the share of right RMs of 138 runs (46 texts, three runs each), with its 95% confidence interval in brackets. The models sit in the groups and order of Table 6.5, which gives the counts and the times. A dash marks a level that the model, or the tool that calls it, does not offer. Haiku 5.5 at max ran in two sessions, since a usage limit stopped it after 37 runs.

| Model | none | low | medium | high | max |
|---|---|---|---|---|---|
| **Called through a provider** |  |  |  |  |  |
| Default pair | 76% (68-82) | 97% (93-99) | 99% (95-100) | 100% (97-100) | 100% (97-100) |
| Haiku 5.5 | -- | 96% (91-98) | 97% (93-99) | 99% (96-100) | 100% (97-100) |
| GPT-6 Luna | 68% (60-75) | 64% (56-72) | 72% (64-79) | 97% (93-99) | 99% (96-100) |
| **On the university's cluster** |  |  |  |  |  |
| Muse Glimmer 30B | -- | 88% (82-93) | 96% (91-98) | 96% (92-98) | 94% (89-97) |
| Gemma 4 31B | 79% (71-85) | -- | -- | 96% (91-98) | -- |
| Qwen3.8 27B | 70% (62-77) | 96% (92-98) | 98% (94-99) | -- | 100% (97-100) |
| gpt-oss-120b | -- | 72% (64-79) | 86% (79-90) | 91% (85-95) | -- |
| **On the PC used for this thesis** |  |  |  |  |  |
| Qwen3.5 9B | 25% (18-32) | -- | -- | 69% (61-76) | -- |
| Gemma 4 12B | 23% (17-31) | -- | -- | 80% (73-86) | -- |
| gpt-oss-20b | -- | 48% (40-56) | 59% (51-67) | 67% (58-74) | -- |
| Llama 3.1 8B | 5% (2-10) | -- | -- | -- | -- |

Llama 3.1 8B, which has no thinking mode, gets 7 of 138 right, although as its own Critic it accepts 120 of its 138 RMs.

Every run of the two studies has a limit of one hour. Nine runs reached it, six of Qwen3.8 27B with thinking off and three of Llama 3.1 8B. Each was run once more with the same settings, and its second result counts. A run cut short by a provider's usage limit was also run again, and only its second run counts.
