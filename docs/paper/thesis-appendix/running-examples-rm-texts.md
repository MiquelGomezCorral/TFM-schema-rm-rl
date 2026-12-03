- Was: the two listings of Appendix "Running examples" that gave the text of the RM of the dropped key and of the careful key (Listings F.1 and F.2 of the thesis as it stood on 2026-12-03). They left the thesis that day, because each RM is drawn in the same appendix. The text of the RM of the sequence stays in the thesis, in Chapter 3.
- Where its data, scripts and pages live: the drawings of the three running examples are in [`paper/images/running/`](../../../paper/images/running/). The format of an RM text is described in [`rm-format.md`](rm-format.md).

# The RM texts of two running examples

Both RMs were built by FARM from the description of the DoorKey 8x8 environment, at the first attempt, and neither was edited by hand.

## Dropped key

Task: *Reach the goal, and if you drop the key, pick it up right away.*

```
REWARD_MACHINE:
STATES: u0, u1, u2, u3, u4
INITIAL_STATE: u0
FINAL_STATES: u2
REJECTING_STATES: u4
DEFAULT_REWARD: 0
TRANSITION_FUNCTION:
(u0, !at_goal&key_lost) -> u1
(u0, at_goal&!key_lost) -> u2
(u0, at_goal&key_lost) -> u3
(u1, !at_goal&!has_key) -> u4
(u1, !at_goal&has_key&!key_lost) -> u0
(u1, at_goal&!has_key) -> u4
(u1, at_goal&has_key&!key_lost) -> u2
(u1, at_goal&has_key&key_lost) -> u3
(u3, !has_key) -> u4
(u3, has_key&!key_lost) -> u2
REWARD_FUNCTION:
(u0, !at_goal&key_lost, u1) -> -1
(u0, at_goal&!key_lost, u2) -> 11
(u1, !at_goal&!has_key, u4) -> -10
(u1, !at_goal&has_key&!key_lost, u0) -> 1
(u1, at_goal&!has_key, u4) -> -10
(u1, at_goal&has_key&!key_lost, u2) -> 12
(u1, at_goal&has_key&key_lost, u3) -> 1
(u3, !has_key, u4) -> -10
(u3, has_key&!key_lost, u2) -> 11
```

## Careful key

Task: *Reach the goal, ideally without ever losing the key.*

```
REWARD_MACHINE:
STATES: u0, u1
INITIAL_STATE: u0
FINAL_STATES: u1
DEFAULT_REWARD: 0
TRANSITION_FUNCTION:
(u0, !at_goal&key_lost) -> u0
(u0, at_goal&!key_lost) -> u1
(u0, at_goal&key_lost) -> u1
REWARD_FUNCTION:
(u0, !at_goal&key_lost, u0) -> -1
(u0, at_goal&!key_lost, u1) -> 11
(u0, at_goal&key_lost, u1) -> 10
```
