# Natural-Language Task and LTLf Contract

## Purpose

The user writes ordinary task language. The language model grounds that language to a
closed set of environment propositions and temporal patterns. Deterministic code then
constructs the LTLf formula and Reward Machine (RM). The language model must not write
LTLf, invent propositions, or design RM states and transitions directly.

This separates three concepts that must not be conflated:

1. **Propositions** are Boolean facts emitted by the environment, such as
   `has_key` or `passenger_delivered`.
2. **Temporal patterns** define how proposition truth values must evolve over a finite
   trace, such as “eventually” or “always”.
3. **Natural-language paraphrases** are the unrestricted ways a non-expert may express
   one of those patterns.

## Proposition contract

The environment Markdown remains the sole owner of the proposition vocabulary. Each
proposition description must state exactly when the proposition is true. Two semantic
kinds are relevant:

- **Event proposition:** true only on the step where an event occurs, for example
  `passenger_picked_up`.
- **Condition proposition:** true on every step where a condition holds, for example
  `door_open`.

This distinction matters. “Always deliver the passenger” is not meaningful when
`passenger_delivered` is a one-step event, while “always keep the door closed” is
meaningful when `door_closed` is a condition. The current Markdown syntax does not
encode the kind, so the description and human review must establish it until explicit
metadata is justified.

## Temporal pattern catalogue

The catalogue defines semantics, not keywords. The examples are guidance for the
language model; matching must be based on meaning and grounded propositions rather
than exact wording. The model reads the same catalogue, with cue words and worked
examples, from one prompt file that both the Generator and the Critic load:
`app/src/prompts/compiler-rm/declare-templates.md`. Extend it there; a new template also
needs an entry in `SUPPORTED_TEMPLATES` (`app/src/engines/structured.py`).

| Template | IBM LTLf (`to_ltlf()`) | Meaning on a finite trace | Example ordinary language |
|---|---|---|---|
| `Existence(a)` | `F(a)` | `a` is true at least once. | "Make sure a happens"; "eventually reach a". |
| `ExistenceTwo(a)` | `F(a & X(F(a)))` | `a` is true at two distinct time points. | "Do a twice"; "after doing a, do it again". |
| `Absence(a)` | `!F(a)` | `a` is never true. | "Never do a"; "avoid a". |
| `RespondedExistence(a,b)` | `F(a) -> F(b)` | If `a` happens, `b` happens too, in any order. | "If you open the door, also hold the key at some point". |
| `Response(a,b)` | `G(a -> F(b))` | Every `a` is followed later by `b`. | "Every time you pick up a, place it somewhere afterwards". |
| `Precedence(a,b)` | `(!b U a) \| G(!b)` | No `b` before `a`; also true when neither happens. A required `b` needs `Existence(b)` too. | "Open the door only after taking the key". |
| `ChainResponse(a,b)` | `G(a -> X(b))` | Every `a` is followed by `b` on the very next step. | "Right after a, do b". |
| `NotCoExistence(a,b)` | `F(a) -> !F(b)` | `a` and `b` never both happen. | "Never do both a and b". |

All 8 are executable, each with a `hard` or `soft` priority. The formula is always IBM's; the
priority only changes how RM refinement treats the clause (see
`docs/COMPILER_REWARD_DESIGN.md`). Patterns outside IBM's set (`Always`, `Next`,
`EventuallyAlways`) are not exposed.

## Natural-language interpretation contract

For each task, the model must:

1. Identify one or more atomic requirements expressed by the user.
2. Map every requirement to exactly one supported temporal pattern.
3. Ground every pattern argument to a declared proposition identifier.
4. Preserve explicit ordering and repetition; never weaken a requirement to a simpler
   pattern merely because it is supported.
5. Refuse when the language is ambiguous, requires an unsupported pattern, or refers
   to an unavailable environment fact.

Critic prompts receive the original task, each normalized clause, and its grounded
propositions, canonical LTLf, and reward/violation behavior. This makes interpretation
errors visible before formal compilation.

Examples:

| User task | Normalized interpretation |
|---|---|
| “Could you make sure passenger one gets there eventually?” | `Existence(passenger_1_delivered)` |
| “Pick up the parcel again later.” | `ExistenceTwo(parcel_picked_up)` |
| “Do not enter the restricted area.” | `Absence(in_restricted_area)` |
| “Once stable, remain stable until the run ends.” | `EventuallyAlways(stable)` |
| “I would rather collect the key before opening the door.” | `Precedence(key_collected, door_opened)` with soft priority |

### Asking for an order, or not

The words below are examples; other words with the same meaning work the same way.

- Order words order steps. "Take the key, then open the door." The key comes first, and the door
  must be opened.
- Steps in one sentence keep their order. "Take the key, open the door and pick up the box." Key,
  then door, then box.
- A full stop or a semicolon starts a new point with no order. "Take the key. Pick up the box."
  Both must happen, in any order. Start the second sentence with "Then" to order it.
- Rules are not steps. "Pick up the box, and never drop the key." The box is required; the ban
  holds the whole time.
- Steps after "whenever" belong to its rule. "Whenever the siren rings, turn it off and get to the
  exit." makes the exit a step of the rule, needed only after you turn the siren off. Put a goal
  first or in its own sentence: "Get to the exit. Whenever the siren rings, turn it off."
- Nothing to order, no order. "Pick up the key and the ball." Each must happen, in any order.
- To leave steps unordered inside one sentence, say so. "Take the key and pick up the ball in any
  order, then open the door." The key and the ball come in any order, both before the door.
- A count or a state is never a step. "Hold the key on two moves, open the door and reach the
  goal." orders only the door and the goal.
- A step that needs another is ordered. "Open the door with the key." The key comes first.
- A condition means the same at either end of its sentence. "Open the door if you take the key."
  is "If you take the key, open the door.": after you take the key, open the door; if you never
  take it, the door is not needed. Add "also" or "at some point" to drop the timing: "If you take
  the key, also open the door." With "also", the door must be open at some time, before or after.
- "Then" after a rule. "If you move the ball, also take the key. Then pick up the box." The box
  is required and comes after the key, and after the ball move if there is one; moving the ball
  stays optional.

A stated order stays in the machine even when the environment already forces it.

### Wordings that read two ways

Everyday language often allows two readings, and the model may take either one. In the final run
(2026-11-22, generator at maximum thinking), every rule set that differed from a card's answer came
from a sentence a person could also read the model's way. Write the reading you want:

- "Try to move the ball before you take the key." can also mean "try to move the ball, and do it
  before the key". That adds a soft "move the ball at some point" beside the order. To ask only
  for the order, make the second step the condition: "If you take the key, try to move the ball
  first."
- "Try not to let zombies through both the top lane and the side lanes." "Both" can mean "not the
  two together" or "neither one nor the other". Say "never both in one run" for the first reading
  and "neither the top lane nor the side lanes" for the second.
- "You may only reach the exit after you flip the switch." can make reaching the exit the aim. If
  the exit is optional, say so: "If you go to the exit, flip the switch first."
- "Put your load down, turn the stove down and pick the load back up." can become an every-time
  rule: after the stove, hold food, even when you carried nothing. A step that applies only
  sometimes needs its condition: "if you were carrying something, pick it back up".
- A fact can already carry a condition. `key_lost` counts only while the door is closed, so "try
  not to both drop the key while the door is still closed and open the door" comes out as "try
  not to drop the key" in an environment where the door has to open.

The rewrites above are suggestions; the benchmark did not test them.

When the benchmark scores a card, a rule set that differs from the card's answer still counts as
right when it is a fair reading of the sentence and its machine still trains the task in the
card's environment. The model gets the environment description, so using what it knows about the environment
is fine. Such answers go in the card's `also_ok`.

## Tasks, clauses, and multiple Reward Machines

One submitted **task** produces one RM. A task may contain several clauses, and those
clauses belong in the same RM when they jointly describe one objective. For example,
“collect the key, open the door, then reach the goal” is one task with nested temporal
requirements, not three unrelated tasks.

Several independent submitted tasks produce several RMs. They must not be merged into
one product RM merely to enable transfer. Following ARM-FM, multi-task learning uses
one task-specific RM per task and trains a shared policy conditioned on the current
RM state's language description or embedding. Transfer comes from that shared policy
and shared subgoal representation, not from physically joining all task automata.

The structured output for a composite task is a list of 1–25 normalized clauses with
conjunction semantics ("all hard clauses must hold"). Disjunction and arbitrary Boolean
nesting remain unsupported; preferences are soft clauses. Each clause is compiled to its own
DFA, then FL-AT builds the reachable intersection. If the task has a hard goal clause but no
reachable final state, it is rejected as having conflicting clauses rather than compiled
into an RM that can never finish; a task with no hard goal clause compiles as rule-only.

## Reward semantics

RM refinement computes every reward from the clause DFAs; the full rules and their sources are
in `docs/COMPILER_REWARD_DESIGN.md`. In short: progress shaping pays `0.1` per step closer to the
goal (the longest remaining path of each clause, summed; idle steps pay 0, cycles sum to 0), finishing pays `+1`, a hard
violation enters one rejecting well (`-1` plus the end penalty of the state it leaves, episode
ends), a pending hard obligation blocks finishing, and each soft clause pays `-0.5` when it breaks and `-0.5` if still pending at the
finish; keeping a soft clause earns nothing. LTLf cannot say "broken again", so by default
(recurrent soft rules on, switched off with `--no-recurrent-soft-penalty`) a soft `Absence`,
`Precedence`, `ChainResponse` or `NotCoExistence` is re-armed after a break and pays `-0.5` at every
new break; with the switch off it pays once. A task with no hard goal clause has no final state.

## Relationship to ARM-FM

ARM-FM generates one language-aligned RM for each task, including multiple RM states
for that task's subgoals. Its multi-task experiment associates tasks with separate
RMs and trains one policy using the language embedding of the active RM state. A novel
composite task receives its own RM and reuses familiar subgoal representations. The
recommended contract above preserves this separation while keeping the present
pipeline safer than ARM-FM: the model selects constrained semantics, one bounded critic
accepts or rejects the result within three attempts, and deterministic formal tools own
the automaton. The critic may be disabled, which warns and accepts every compiler
result without review, and a failed task prevents all batch output writes.
