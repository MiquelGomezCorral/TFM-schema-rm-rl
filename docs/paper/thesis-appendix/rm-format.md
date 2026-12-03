- Was: Appendix C.10, "RM format" (Implementation details). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The format is written by [`app/src/compiler/rm_format.py`](../../../app/src/compiler/rm_format.py). Each bundle keeps the RM text in `reward_machine.txt` (for example [`base-doorkey`](../../../experiments/benchmark/base/bundles/farm/base-doorkey/reward_machine.txt) for FARM and [`base-doorkey`](../../../experiments/benchmark/base/bundles/arm-fm/base-doorkey/reward_machine.txt) for ARM-FM).

# RM format

The format of FARM differs from that of ARM-FM (Listing 2.1) in four points:

- There are no `else` self-loops. A state with no matching transition stays where it is and pays `DEFAULT_REWARD`, which is 0.
- The states with a special role are listed explicitly. `FINAL_STATES` is always written and may be empty. `REJECTING_STATES` is left out when the RM has no well.
- One event expression combines propositions with `!` and `&`, such as `has_key&!door_open`, instead of a separate predicate such as `not_has_key`.
- `REWARD_FUNCTION` lists only the transitions with a reward other than 0.
