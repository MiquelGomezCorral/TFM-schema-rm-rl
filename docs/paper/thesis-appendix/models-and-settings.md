- Was: Appendix C.12, "Models and settings" (Implementation details). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The training settings are the files in [`experiments/benchmark/configs/`](../../../experiments/benchmark/configs/) (the values of the table below are those of `ppo.yaml`; those of the shop are in `ppo-shop.yaml`; `REPRODUCE.md` in [`experiments/benchmark/`](../../../experiments/benchmark/) explains how to rerun). Evidence entries: [`docs/paper/model-comparison/`](../model-comparison/), [`docs/paper/x1-ppo-tune/`](../x1-ppo-tune/) and [`docs/paper/state-embedding-similarity/`](../state-embedding-similarity/).

# Models and settings

Unless stated otherwise, generation uses FARM's default settings: the OpenCode provider, `deepseek-v4.1-flash` as Generator, `glm-5.3-flash` as Critic and thinking level max. The Generator has three attempts by default, and the benchmark gives ten (Section 3.5).

The final run builds FARM's RMs with the code at commit `809dfe3` of the repository of this thesis, and ARM-FM's at that commit or at nearby ones where ARM-FM's code is the same. Its scripted-plan check includes one correction from commit `57a91cb`, the rule for a plan that breaks only soft rules (Section D.3). The running examples (Appendix G) and two more groups of FARM's RMs were built later, with the code of commit `881b22d`. They are the RMs of the delivering and taking-orders tasks of the shop, with and without the siren, and the RM of the box-carry tasks with a soft rule. There the tagger also sees the information that the Critic received. The tagger writes only the state descriptions, so at both commits FARM's clauses, formulas and RMs come from the same Generator, Critic, prompts and compiler.

## Training settings of the benchmark

Every trained task of the benchmark trains with PPO. Table C.1 lists the training values of most tasks, those of the first row of Table D.2.

The state description of the current RM state is embedded into 768 values with `nomic-embed-text`. A small network reduces them to 192 before they join the observation.

**Table C.1. Training values of most tasks.** Most tasks train with these PPO values.

| Setting | Value |
|---|---|
| Learner | PPO |
| Learning rate | 0.001, reduced linearly at each PPO update |
| Discount | 0.99 |
| Advantage estimation | Generalised advantage estimation, λ = 0.95 |
| Clip range | 0.1, with the value function clipped as well |
| Entropy coefficient | 0.01 |
| Value-loss coefficient | 0.5 |
| Parallel environments | 16, with 256 steps each per update |
| Judged episodes | 100 per run; the agent takes its most likely action |
| Step limit per episode | DoorKey 640, UnlockPickup 288, BlockedUnlockPickup 576 and KeyCorridor 480 steps; shop 600 steps |
