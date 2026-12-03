# Smoke: three tasks for a quick generation test

`tasks.json` holds three small tasks on DoorKey 8x8 and UnlockPickup, none of them trained (`train: false`):

- `smoke-doorkey-base`: "Use the key to open the door, then reach the goal."
- `smoke-unlock-pickup-base`: take the matching key, unlock the door and pick up the box.
- `smoke-doorkey-response`: reach the goal, and whenever the agent holds the key, open the door afterwards.

## Which experiment used it

None of the experiments of the thesis, as far as the files show. The folder is a check before a full generation: `../scripts/generate.sh --suite smoke` generates 3 tasks x 2 methods with small caps on calls and time, before the budget decision allows the full suites (`../REPRODUCE.md`, section 2). The entries [`docs/paper/s6-generation-cost/`](../../../docs/paper/s6-generation-cost/) and [`docs/paper/s6-cross-critic-caution/`](../../../docs/paper/s6-cross-critic-caution/) were measured on this test.

The folder holds no bundles. `generate.sh` writes the output of a smoke run to `outputs/wave-tests/smoke/<method>/`, which Git ignores.
