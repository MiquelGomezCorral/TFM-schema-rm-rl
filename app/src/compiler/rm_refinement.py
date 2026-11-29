"""RM refinement: turn the intersection of the clause DFAs into the task Reward Machine.

The file holds these thesis steps, with a section comment above the code of each:

- Step 2.1 · Clause DFAs: merging MONA's "no step yet" start state (``_merge_start_state``).
- Step 2.2 · Progress marking: state tagging (``_progress_marks``) and edge insertion
  (``_rearm_violated``).
- Step 2.3 · Intersection of DFAs (``_intersect_clauses``, which calls FL-AT).
- Step 3 · RM refinement: Outcome marking (``_mark_outcomes``), RM simplification (folding a
  soft Absence, minimisation), Reward assignment (``_assign_rewards``) and the loop check of
  RM validation (``_has_rewarding_loop``). The order check of RM validation is in
  ``src/arm_fm/pay_order.py``.

FL-AT builds the synchronous intersection of the clause DFAs and says which DFA state each of
its states is in. Everything else lives here; FL-AT's own rewards and accepting states are
ignored.
"""

import itertools
from collections import defaultdict, deque
from collections.abc import Collection, Iterable, Sequence
from copy import deepcopy
from dataclasses import dataclass, fields, replace
from enum import StrEnum
from typing import NamedTuple, Self

import networkx as nx
from flat_tool import automatas_to_rm

from src.config import Configuration

from .reward_machine import (
    EndJudgment,
    RewardMachineStructure,
    Transition,
    evaluate_boolean_guard,
    parse_boolean_guard,
)

_WELL = "W"
_FINAL = "F"
_EPSILON = 1e-9


class ProgressMark(StrEnum):
    """The progress mark of a clause DFA state: done, still open, or unable to accept again.

    The mark belongs to the DFA state. A soft rule's violated state may still be left in the
    Reward Machine when the recurrent soft penalty is on, unless ``fold_soft_absence`` folds it
    into a satisfied twin (``_violated_twins``).
    """

    SATISFIED = "satisfied"
    PENDING = "pending"
    VIOLATED = "violated"


# No soft clause pays a bonus for finishing while it holds; the key stays for the lookup.
_FINISH_REWARD = {
    ProgressMark.SATISFIED: 0.0,
    ProgressMark.PENDING: Configuration.SOFT_PENDING_AT_FINISH_REWARD,
    ProgressMark.VIOLATED: 0.0,
}


class _Edge(NamedTuple):
    source: str
    guard: str
    destination: str


@dataclass(frozen=True)
class _Intersection:
    initial: str
    alphabet: set[str]
    edges: list[_Edge]
    marks: dict[str, tuple[ProgressMark, ...]]  # per intersection state, one mark per clause
    # per intersection state, the chain-weighted stages each clause still owes
    # (what the end judgment counts)
    open_steps: dict[str, tuple[int, ...]]
    # per edge, the soft clauses it breaks that no mark shows: their violated state was folded
    # into a twin (see ``_violated_twins``), so the destination reads as kept
    breaks: dict[_Edge, tuple[int, ...]]


@dataclass(frozen=True)
class RefinementResult:
    """The task Reward Machine, whether it has a hard goal, and the inert soft clauses.

    Soft clauses are listed by index; an inert one never changes a reward.
    """

    reward_machine: RewardMachineStructure
    hard_goal: bool
    inert_soft_clauses: tuple[int, ...]


@dataclass(frozen=True)
class RewardSwitches:
    """Which reward parts the machine pays; a part switched off pays 0.

    The defaults are the ``Configuration`` class defaults, and the field names are its field
    names. Completion is never switched off. ``reward_end_judgment`` and ``reward_promise_cost``
    are off by default. ``soft_break_cost`` is what one soft break costs, in pay units. The
    recurrent soft penalty and ``fold_soft_absence`` (on by default; it needs the penalty on)
    change the machine's structure (see ``_rearm_violated`` and ``_violated_twins``), and so does
    ``minimize_machine`` (on by default; see ``_merge_equivalent``); the other switches only
    change the rewards (and, for the end judgment, the machine's end lines).

    ``hard_ceiling`` is on by default. Where soft rules repeat it needs ``step_limit``, the
    level's step limit: it prices the hard break above the discounted soft ceiling for ``gamma``
    and for ``soft_breaks_per_step``, how many soft rules can break on one step (see
    ``hard_break_price``). The manifest records all three, so a run can refuse a bundle priced
    for other values. Off, the hard break costs the flat ``Configuration.WELL_REWARD``.
    """

    reward_progress: bool = Configuration.reward_progress
    reward_well: bool = Configuration.reward_well
    reward_soft_break: bool = Configuration.reward_soft_break
    reward_soft_pending: bool = Configuration.reward_soft_pending
    reward_end_judgment: bool = Configuration.reward_end_judgment
    reward_promise_cost: bool = Configuration.reward_promise_cost
    recurrent_soft_penalty: bool = Configuration.recurrent_soft_penalty
    fold_soft_absence: bool = Configuration.fold_soft_absence
    minimize_machine: bool = Configuration.minimize_machine
    soft_break_cost: float = Configuration.soft_break_cost
    hard_ceiling: bool = Configuration.hard_ceiling
    gamma: float = Configuration.gamma
    step_limit: int | None = Configuration.step_limit
    soft_breaks_per_step: int = Configuration.soft_breaks_per_step

    @classmethod
    def from_config(cls, CONFIG: Configuration) -> Self:
        """The switches a run's configuration sets."""
        return cls(**{item.name: getattr(CONFIG, item.name) for item in fields(cls)})

    def prices_soft_stream(self, soft_rules: bool) -> bool:
        """Whether the hard break is priced above a stream of soft breaks (the ceiling applies).

        It does where the ceiling is on and a soft rule's breaks repeat and cost something; any
        other machine keeps the flat well price.
        """
        return (
            self.hard_ceiling
            and self.recurrent_soft_penalty
            and self.reward_soft_break
            and soft_rules
        )


def build_reward_machine(
    dfas: Sequence[dict], soft: Sequence[bool], switches: RewardSwitches | None = None
) -> RefinementResult:
    """Intersect the clause DFAs and refine the intersection into one Reward Machine.

    ``soft[i]`` marks clause ``i`` soft; the others are hard. With ``recurrent_soft_penalty`` a
    soft rule's violated state takes the start state's edges, so each new break pays again
    instead of once per episode; with ``fold_soft_absence`` a soft Absence's violated state then
    folds into the satisfied state it equals, so its break is a penalised loop. Without a hard
    goal clause the machine has no final state (a rule-only task) and progress aims at the states
    where no clause is pending. With
    ``reward_end_judgment`` the machine carries an end judgment for the stages still owed where
    the environment ends the episode; without it the runtime pays the flat time-limit penalty on
    a truncated step that did not terminate, and nothing on a termination. The other
    ``switches`` default to the ``Configuration`` class defaults. With ``minimize_machine`` the
    rewarded states that no step sequence can tell apart are merged into one. Each clause DFA that
    MONA gave a "no step yet" start loses it first (``_merge_start_state``), so an idle first step
    pays like any other idle step.
    Raises ``ValueError`` on a non-total DFA, conflicting clauses, a rewarding loop, or
    a ``hard_ceiling`` that prices repeating soft breaks or a promise cost that penalises a hard
    break without a ``step_limit``.
    """
    switches = switches or RewardSwitches()
    if len(dfas) != len(soft):
        raise ValueError(
            f"Expected one DFA per clause, got {len(dfas)} DFAs for {len(soft)} clauses"
        )

    for index, dfa in enumerate(dfas):
        _check_complete(index, dfa)
    # The chain weights read the DFAs as MONA gave them: once merged, the start is a real state
    # (see ``_forced_propositions``) and the hand-offs that open a chained rule would be lost.
    chain_weights = _chain_weights(dfas)
    dfas = [_merge_start_state(dfa) for dfa in dfas]

    hard_clauses = [index for index, is_soft in enumerate(soft) if not is_soft]
    soft_clauses = [index for index, is_soft in enumerate(soft) if is_soft]
    hard_goal = any(_is_goal(dfas[index]) for index in hard_clauses)

    rearm = [switches.recurrent_soft_penalty and is_soft for is_soft in soft]
    intersection = _intersect_clauses(dfas, chain_weights, rearm, switches.fold_soft_absence)
    edges, finals = _mark_outcomes(intersection, hard_clauses, hard_goal)
    initial = intersection.initial
    rewarded, paying = _assign_rewards(edges, intersection, finals, soft_clauses, switches)
    if switches.minimize_machine:
        initial, rewarded = _merge_equivalent(initial, rewarded, intersection, finals, soft_clauses)
    machine = _structure(initial, rewarded, finals, intersection, soft_clauses)
    if not switches.reward_end_judgment:
        machine = replace(machine, judgment=None)
    if _has_rewarding_loop(machine):
        raise ValueError("Reward Machine has a positive reward cycle")

    inert = tuple(index for index in soft_clauses if index not in paying)
    return RefinementResult(machine, hard_goal, inert)


# ======================================================================================
#               Step 2.2 · Progress marking (state tagging, edge insertion)
# ======================================================================================


def _progress_marks(dfa: dict) -> dict[str, ProgressMark]:
    """State tagging: mark each DFA state satisfied (accepting), pending or violated.

    A pending state is not accepting but can still reach an accepting one; a violated state
    cannot.
    """
    accepting = set(dfa["accepting_states"])
    can_accept = _reaching(_graph(dfa["states"], _dfa_edges(dfa)), accepting)
    return {
        state: (
            ProgressMark.SATISFIED
            if state in accepting
            else ProgressMark.PENDING
            if state in can_accept
            else ProgressMark.VIOLATED
        )
        for state in dfa["states"]
    }


def progress_marks(dfa: dict) -> dict[str, ProgressMark]:
    """Read-only public view of the progress marks, for the critic clues."""
    return _progress_marks(dfa)


def _check_complete(index: int, dfa: dict) -> None:
    """Reject a clause DFA with no, or several, transitions from a state on some valuation."""
    alphabet = sorted(dfa["alphabet"])
    guards = defaultdict(list)
    for (source, guard), _ in dfa["transitions"].items():
        guards[source].append(parse_boolean_guard(guard, alphabet))

    for state in dfa["states"]:
        for values in itertools.product((False, True), repeat=len(alphabet)):
            valuation = dict(zip(alphabet, values, strict=True))
            matches = sum(evaluate_boolean_guard(guard, valuation) for guard in guards[state])
            if matches != 1:
                raise ValueError(
                    f"Clause {index + 1} DFA has {matches} transitions from state {state} "
                    f"on {valuation}; every state needs exactly one per valuation"
                )


def _is_goal(dfa: dict) -> bool:
    """A goal clause is still unsatisfied after a step where no proposition is true."""
    quiet = _quiet_destination(_dfa_edges(dfa), dfa["initial_state"], dfa["alphabet"])
    return quiet not in dfa["accepting_states"]


def _dfa_edges(dfa: dict) -> list[tuple[str, str, str]]:
    return [
        (source, guard, destination) for (source, guard), destination in dfa["transitions"].items()
    ]


def _quiet_destination(
    transitions: Iterable[tuple[str, str, str]], source: str, alphabet: Collection[str]
) -> str:
    """Where ``source`` goes on a step where no proposition is true."""
    return _destination(transitions, source, alphabet, dict.fromkeys(alphabet, False))


def _destination(
    transitions: Iterable[tuple[str, str, str]],
    source: str,
    alphabet: Collection[str],
    valuation: dict[str, bool],
) -> str:
    """Where ``source`` goes on one valuation of ``alphabet``."""
    for start, guard, destination in transitions:
        if start == source and evaluate_boolean_guard(
            parse_boolean_guard(guard, alphabet), valuation
        ):
            return destination
    raise ValueError(f"State {source} has no transition on {valuation}")


def _rearm_violated(dfa: dict, dfa_marks: dict[str, ProgressMark]) -> dict:
    """Edge insertion: copy ``dfa`` so each violated state leaves the way the start state does.

    A violated state drops its own edges and takes the start's: a step that would not break
    the rule goes where it would from the start, and a step that would break it again stays,
    penalised again as a new break (``_breaks``). No state is added.
    """
    start = dfa["initial_state"]
    violated = {state for state, mark in dfa_marks.items() if mark is ProgressMark.VIOLATED}
    start_edges = [
        (guard, destination)
        for (source, guard), destination in dfa["transitions"].items()
        if source == start
    ]

    rearmed = deepcopy(dfa)
    rearmed["transitions"] = {
        (source, guard): destination
        for (source, guard), destination in dfa["transitions"].items()
        if source not in violated
    }
    for state in violated:
        for guard, destination in start_edges:
            rearmed["transitions"][(state, guard)] = (
                state if destination in violated else destination
            )
    return rearmed


# ======================================================================================
#          Step 3 · RM refinement: RM simplification (folding a soft Absence)
# ======================================================================================


def _is_absence(dfa: dict, dfa_marks: dict[str, ProgressMark]) -> bool:
    """Whether ``dfa`` is ``Absence``'s shape: every live state breaks on the one proposition.

    A state that is not violated goes to a violated state when the proposition holds and to a
    live one when it does not, so a break is penalised alike from every live state. Only then
    is a violated state's twin safe to fold (``_violated_twins``). The DFA of a template that
    repeats its proposition (``NotCoExistence(x, x)``) is this one too.
    """
    if len(dfa["alphabet"]) != 1:
        return False

    edges = _dfa_edges(dfa)
    (name,) = dfa["alphabet"]
    for state, mark in dfa_marks.items():
        if mark is ProgressMark.VIOLATED:
            continue
        broken = dfa_marks[_destination(edges, state, dfa["alphabet"], {name: True})]
        clean = dfa_marks[_destination(edges, state, dfa["alphabet"], {name: False})]
        if broken is not ProgressMark.VIOLATED or clean is ProgressMark.VIOLATED:
            return False
    return True


def _violated_twins(rearmed: dict, dfa_marks: dict[str, ProgressMark]) -> dict[str, str]:
    """Map each violated state of a re-armed DFA to a satisfied state with the same exits.

    The two are twins when every guard leads to the same state once the violated state counts as
    the twin. A twin's DFA state can stand for it in the intersection: the rows are the same
    and only the mark differs, which the edge into the violated state (``_Intersection.breaks``)
    carries.
    A violated state with no twin is left out.
    """
    exits = defaultdict(set)
    for (source, guard), destination in rearmed["transitions"].items():
        exits[source].add((guard, destination))

    def exits_as(state: str, violated: str, twin: str) -> set[tuple[str, str]]:
        return {(guard, twin if end == violated else end) for guard, end in exits[state]}

    satisfied = sorted(state for state, mark in dfa_marks.items() if mark is ProgressMark.SATISFIED)
    twins = {}
    for violated in sorted(
        state for state, mark in dfa_marks.items() if mark is ProgressMark.VIOLATED
    ):
        for twin in satisfied:
            if exits_as(violated, violated, twin) == exits_as(twin, violated, twin):
                twins[violated] = twin
                break
    return twins


# ======================================================================================
#     Step 3 · RM refinement: Reward assignment (the stages each clause still owes)
# ======================================================================================


def _steps_to_accept(dfa: dict) -> dict[str, int]:
    """The longest path from each DFA state to an accepting one; states that reach none are left out.

    Accepting states absorb: their outgoing edges are left out, so a rule that waits for an answer
    (``Response``) still has one. Each cycle is collapsed to one node, so no loop can be farmed.
    """
    accepting = set(dfa["accepting_states"])
    graph = _graph(dfa["states"], [edge for edge in _dfa_edges(dfa) if edge[0] not in accepting])
    dag = nx.condensation(graph.subgraph(_reaching(graph, accepting)))
    steps: dict[int, int] = {}
    for component in reversed(list(nx.topological_sort(dag))):
        if accepting.isdisjoint(dag.nodes[component]["members"]):
            steps[component] = 1 + max(steps[child] for child in dag.successors(component))
        else:
            steps[component] = 0
    return {state: steps[component] for state, component in dag.graph["mapping"].items()}


def _forced_propositions(dfa: dict, closing: bool) -> set[str]:
    """The propositions every closing (or, if not ``closing``, opening) edge of the DFA forces true.

    A closing edge takes the rule from pending to satisfied; an opening one takes it from not
    pending to pending. The edges that leave the DFA's own start state are skipped. In a rule
    clause the start is MONA's "no step yet" duplicate, and the state after an idle step repeats
    its edges, so nothing is lost; callers pass the DFA before ``_merge_start_state``, because
    once the start is that real state, skipping it would drop the edge that opens the rule. In a
    goal clause such as Existence the start is a real state, so its closing edge is skipped too
    and the clause forces nothing when closing. A rule that different events can close or open
    forces nothing, so it hands off to no one.
    """
    alphabet = sorted(dfa["alphabet"])
    marks = _progress_marks(dfa)
    forced_per_edge = []
    for (source, guard), destination in dfa["transitions"].items():
        before, after = marks[source], marks[destination]
        if closing:
            matches = before is ProgressMark.PENDING and after is ProgressMark.SATISFIED
        else:
            matches = before is not ProgressMark.PENDING and after is ProgressMark.PENDING
        if source == dfa["initial_state"] or not matches:
            continue

        parsed = parse_boolean_guard(guard, alphabet)
        valuations = (
            dict(zip(alphabet, values, strict=True))
            for values in itertools.product((False, True), repeat=len(alphabet))
        )
        true_on = [
            valuation for valuation in valuations if evaluate_boolean_guard(parsed, valuation)
        ]
        forced_per_edge.append(
            {name for name in alphabet if true_on and all(v[name] for v in true_on)}
        )
    return set.intersection(*forced_per_edge) if forced_per_edge else set()


def _chain_weights(dfas: Sequence[dict]) -> list[int]:
    """One weight per clause: 1 plus the weights of every clause that closing it opens.

    Clause ``i`` hands off to clause ``j`` when a proposition that closes ``i`` also opens ``j``.
    Hand-off cycles are collapsed, so a cycle counts once. Takes the DFAs as MONA gave them
    (``_forced_propositions``).
    """
    closing = [_forced_propositions(dfa, closing=True) for dfa in dfas]
    opening = [_forced_propositions(dfa, closing=False) for dfa in dfas]
    hand_offs = nx.DiGraph()
    hand_offs.add_nodes_from(range(len(dfas)))
    hand_offs.add_edges_from(
        (first, second)
        for first, second in itertools.permutations(range(len(dfas)), 2)
        if closing[first] & opening[second]
    )

    chains = nx.condensation(hand_offs)
    weight: dict[int, int] = {}
    for chain in reversed(list(nx.topological_sort(chains))):
        weight[chain] = 1 + sum(weight[next_chain] for next_chain in chains.successors(chain))
    return [weight[chains.graph["mapping"][clause]] for clause in range(len(dfas))]


def _open_steps(dfa: dict, dfa_marks: dict[str, ProgressMark], weight: int) -> dict[str, int]:
    """The steps each state of the clause DFA still needs, times the clause's chain weight.

    A violated state counts 0: a broken soft rule was paid when it broke, and a broken hard rule
    ends in the well.
    """
    steps = _steps_to_accept(dfa)
    return {
        state: 0 if dfa_marks[state] is ProgressMark.VIOLATED else weight * steps[state]
        for state in dfa["states"]
    }


# ======================================================================================
#                           Step 2.3 · Intersection of DFAs
# ======================================================================================


def _intersect_clauses(
    dfas: Sequence[dict], chain_weights: Sequence[int], rearm: Sequence[bool], fold: bool
) -> _Intersection:
    # Marks come from the original DFAs: the re-armed state would read as pending, and its
    # break would never be paid.
    clause_marks = [_progress_marks(dfa) for dfa in dfas]
    # FL-AT annotates its input DFAs in place, so it gets copies.
    copies = [
        _rearm_violated(dfa, dfa_marks) if rearm_clause else deepcopy(dfa)
        for dfa, dfa_marks, rearm_clause in zip(dfas, clause_marks, rearm, strict=True)
    ]
    # A soft Absence has a broken state equal to a satisfied one: the clause is one state, and its
    # break an edge mark. FL-AT merges parallel edges, so the fold happens on the intersection.
    twins = [
        _violated_twins(used, dfa_marks)
        if fold and rearm_clause and _is_absence(dfa, dfa_marks)
        else {}
        for dfa, used, dfa_marks, rearm_clause in zip(
            dfas, copies, clause_marks, rearm, strict=True
        )
    ]
    # Steps are measured on the DFAs the intersection uses, before FL-AT touches them.
    clause_steps = [
        _open_steps(used, dfa_marks, weight)
        for used, dfa_marks, weight in zip(copies, clause_marks, chain_weights, strict=True)
    ]
    machine = automatas_to_rm(copies, [1] * len(dfas))

    # Intersection states that differ only by a folded violated state are one; the first
    # stands in.
    folded = {
        state: tuple(twin.get(name, name) for twin, name in zip(twins, clause_states, strict=True))
        for state, clause_states in machine["state_tuples"].items()
    }
    stand_in: dict[tuple[str, ...], str] = {}
    for state, clause_states in folded.items():
        stand_in.setdefault(clause_states, state)
    standing = {state: stand_in[clause_states] for state, clause_states in folded.items()}
    kept = [state for state, stand in standing.items() if state == stand]

    marks = {
        state: tuple(
            dfa_marks[clause_state]
            for dfa_marks, clause_state in zip(clause_marks, folded[state], strict=True)
        )
        for state in kept
    }
    open_steps = {
        state: tuple(
            steps[clause_state]
            for steps, clause_state in zip(clause_steps, folded[state], strict=True)
        )
        for state in kept
    }
    edges = []
    breaks = {}
    for (source, guard), (destination, _) in machine["transitions"].items():
        if standing[source] != source:
            continue  # a folded state's exits are its stand-in's
        edge = _Edge(source, guard, standing[destination])
        edges.append(edge)
        entered = machine["state_tuples"][destination]
        broke = tuple(
            clause
            for clause, (twin, name) in enumerate(zip(twins, entered, strict=True))
            if name in twin
        )
        if broke:
            breaks[edge] = broke
    return _Intersection(
        standing[machine["initial_state"]], machine["alphabet"], edges, marks, open_steps, breaks
    )


# ======================================================================================
#                        Step 3 · RM refinement: Outcome marking
# ======================================================================================


def _mark_outcomes(
    intersection: _Intersection, hard_clauses: Sequence[int], hard_goal: bool
) -> tuple[list[_Edge], set[str]]:
    """Send hard violations and dead ends to the well; return the kept edges and the finals.

    A final is a state where every hard clause holds, and only a task with a hard goal has
    any. Finals absorb, so their outgoing edges are dropped before anything else is judged.
    """
    marks = intersection.marks
    edges = intersection.edges
    dead = {
        state
        for state, states in marks.items()
        if any(states[index] is ProgressMark.VIOLATED for index in hard_clauses)
    }

    finals: set[str] = set()
    if hard_goal:
        finals = {
            state
            for state, states in marks.items()
            if all(states[index] is ProgressMark.SATISFIED for index in hard_clauses)
        }
        edges = [edge for edge in edges if edge.source not in finals]
        dead = set(marks) - _reaching(_graph(marks, edges), finals)

    edges = _redirect(edges, dead)
    reachable = nx.descendants(_graph(marks, edges), intersection.initial) | {intersection.initial}
    kept = [edge for edge in edges if edge.source in reachable]
    if hard_goal and not any(edge.destination in finals for edge in kept):
        raise ValueError(
            "Task has conflicting clauses: no step reaches a final state while every hard "
            "clause holds"
        )
    return kept, finals


def _redirect(edges: Iterable[_Edge], targets: set[str]) -> list[_Edge]:
    """Point every edge that enters ``targets`` at the well."""
    return [
        edge._replace(destination=_WELL) if edge.destination in targets else edge for edge in edges
    ]


# ======================================================================================
#             Step 2.1 · Clause DFAs: merging MONA's start state (before the marks)
# ======================================================================================


def _merge_start_state(dfa: dict) -> dict:
    """Return ``dfa`` without MONA's "no step yet" start when it is a twin of its idle successor.

    A twin has nothing re-entering it and goes to the same state as its idle successor on every
    input, and the successor is not the start itself or a violated state. Then the successor
    becomes the start, keeping its own acceptance; the old start goes with its own. The input is
    not changed. Without the merge the start would sit one step further from done, and an idle
    first step would pay progress. No catalog template is broken by an idle step, so the merge
    changes no other reward.
    """
    start = dfa["initial_state"]
    alphabet = sorted(dfa["alphabet"])
    edges = _dfa_edges(dfa)
    idle = _quiet_destination(edges, start, alphabet)
    if (
        idle == start
        or any(destination == start for _, _, destination in edges)
        or _progress_marks(dfa)[idle] is ProgressMark.VIOLATED
    ):
        return dfa

    for values in itertools.product((False, True), repeat=len(alphabet)):
        valuation = dict(zip(alphabet, values, strict=True))
        if _destination(edges, start, alphabet, valuation) != _destination(
            edges, idle, alphabet, valuation
        ):
            return dfa

    merged = dict(dfa)
    merged["initial_state"] = idle
    merged["states"] = dfa["states"] - {start}
    merged["accepting_states"] = dfa["accepting_states"] - {start}
    merged["transitions"] = {
        key: destination for key, destination in dfa["transitions"].items() if key[0] != start
    }
    return merged


# ======================================================================================
#                       Step 3 · RM refinement: Reward assignment
# ======================================================================================


def _assign_rewards(
    edges: Sequence[_Edge],
    intersection: _Intersection,
    finals: set[str],
    soft_clauses: Sequence[int],
    switches: RewardSwitches,
) -> tuple[list[tuple[_Edge, float]], set[int]]:
    """Reward each edge from its destination's progress marks; also return the soft clauses paid.

    An edge into the well pays the well reward, the end penalty of the state it leaves (the
    stages it still owes, ``_owed``) and the progress taken back (see ``_progress``), so a break
    always costs more than timing out there.
    Progress pays a soft clause where the clause starts or stops waiting. That is a proxy,
    approximate both ways: it can call a clause paid
    that changes nothing, or inert when it changes rewards. It follows the ``switches``: a part
    switched off pays 0, so a soft clause that only that part paid counts as inert. With the
    promise cost on, every edge out of a state with a hard promise open (the finishing edges
    too) pays it once; idle loops there become penalised edges, so they stay in the machine. An
    edge into the well from such a state pays it ``step_limit`` times, the most that keeping
    the promise open to the end could cost, so a hard break never pays more than keeping it.
    """
    marks = intersection.marks
    progress = (
        _progress(edges, intersection, finals, soft_clauses)
        if switches.reward_progress
        else dict.fromkeys(edges, 0.0)
    )
    paying: set[int] = set()
    rewarded = []
    for edge in edges:
        hard, soft = _owed(intersection.open_steps[edge.source], soft_clauses)
        promise_cost = (
            Configuration.PROMISE_COST_REWARD if switches.reward_promise_cost and hard else 0.0
        )
        if edge.destination == _WELL:
            owed_penalty = (
                hard * Configuration.HARD_FAILED_REWARD + soft * Configuration.SOFT_FAILED_REWARD
                if switches.reward_end_judgment
                else 0.0
            )
            well = _well_price(soft_clauses, switches) if switches.reward_well else 0.0
            if promise_cost:  # the episode ends here, so this step pays the cost of every step left
                if switches.step_limit is None:
                    raise ValueError(
                        "the promise cost charges a hard break over the level's step limit: "
                        "give the level (step_limit, or gym_id and env_kwargs)"
                    )
                promise_cost *= switches.step_limit
            rewarded.append((edge, round(progress[edge] + well + owed_penalty + promise_cost, 9)))
            continue

        finishing = edge.destination in finals
        reward = progress[edge] + promise_cost
        if finishing:
            reward += Configuration.TASK_COMPLETION_REWARD
        for clause in soft_clauses:
            before, after = marks[edge.source][clause], marks[edge.destination][clause]
            broke = clause in intersection.breaks.get(edge, ()) or _breaks(before, after, switches)
            term = _soft_term(broke, after, finishing, switches)
            waits = (before is ProgressMark.PENDING) != (after is ProgressMark.PENDING)
            if term or (waits and progress[edge]):
                paying.add(clause)
                reward += term
        rewarded.append((edge, round(reward, 9)))
    return rewarded, paying


def _breaks(before: ProgressMark, after: ProgressMark, switches: RewardSwitches) -> bool:
    """Whether a step breaks a soft clause: it enters the violated state.

    With the recurrent soft penalty a re-armed violated state only stays violated on a step that
    breaks the rule again, so staying violated is a new break; without it, the break was paid.
    A folded violated state is never read here: its breaks are ``_Intersection.breaks``.
    """
    entered = before is not ProgressMark.VIOLATED
    return after is ProgressMark.VIOLATED and (entered or switches.recurrent_soft_penalty)


def _soft_term(
    broke: bool, after: ProgressMark, finishing: bool, switches: RewardSwitches
) -> float:
    """A soft clause pays when it breaks, and how it ends when the task finishes."""
    term = -switches.soft_break_cost if broke and switches.reward_soft_break else 0.0
    if finishing and switches.reward_soft_pending:
        term += _FINISH_REWARD[after]
    return term


def hard_break_price(
    soft_break_cost: float, gamma: float, step_limit: int, breaks_per_step: int
) -> float:
    """The price of a hard break that no stream of soft breaks outweighs, in the run's discounting.

    ``breaks_per_step`` soft breaks every step for ``step_limit`` steps cost ``soft_break_cost``
    times ``breaks_per_step`` times ``(1 - gamma ** step_limit) / (1 - gamma)`` (``step_limit``
    for ``gamma`` 1) at the start of the episode, and a later hard break discounts both alike.
    The price is that ceiling, or the flat well price when that is more, plus one progress unit.
    Raises ``ValueError`` when ``breaks_per_step`` is below 1.
    """
    if breaks_per_step < 1:
        raise ValueError(f"soft_breaks_per_step must be at least 1, got {breaks_per_step}")
    ceiling = breaks_per_step * soft_break_cost * discounted_steps(step_limit, gamma)
    return -(max(-Configuration.WELL_REWARD, ceiling) + Configuration.PROGRESS_REWARD)


def discounted_steps(steps: int, gamma: float) -> float:
    """What ``steps`` steps of one unit each add up to at discount ``gamma``."""
    return steps if gamma == 1 else (1 - gamma**steps) / (1 - gamma)


def _well_price(soft_clauses: Sequence[int], switches: RewardSwitches) -> float:
    """What the edge into the well pays by itself: the flat well price, or the ceiling price.

    The ceiling rule applies to a machine whose soft breaks repeat and cost something; any other
    machine keeps the flat price. The ceiling assumes ``soft_breaks_per_step`` soft breaks on
    one step, the user's setting: it depends on the environment and the task, not on the clause
    count.
    """
    if not switches.prices_soft_stream(bool(soft_clauses)):
        return Configuration.WELL_REWARD
    if switches.step_limit is None:
        raise ValueError(
            "the hard ceiling prices repeating soft breaks over the level's step limit: "
            "give the level (step_limit, or gym_id and env_kwargs) or turn the ceiling off"
        )
    return hard_break_price(
        switches.soft_break_cost,
        switches.gamma,
        switches.step_limit,
        switches.soft_breaks_per_step,
    )


def _events_to_final(edges: Iterable[_Edge], finals: set[str]) -> dict[str, int]:
    """The fewest events that take each state to a final one; states that reach none are left out.

    A step costs the propositions its guard needs true, and at least 1: the intersection keeps
    the shortcut edges where the next events happen on one step, so plain hops would put the start
    one step from done. A guard of the intersection is a conjunction of literals (``a&!b``), so
    its positive literals are its events.
    """
    towards = nx.MultiDiGraph()
    towards.add_nodes_from(finals)
    for source, guard, destination in edges:
        if source != destination:
            events = sum(1 for literal in guard.split("&") if literal and literal[0] != "!")
            towards.add_edge(destination, source, events=max(1, events))
    return nx.multi_source_dijkstra_path_length(towards, finals, weight="events")


def _progress(
    edges: Sequence[_Edge],
    intersection: _Intersection,
    finals: set[str],
    soft_clauses: Sequence[int],
) -> dict[_Edge, float]:
    """Potential-based shaping: reward each step closer to done, penalise each step back.

    With a final, the hard stages are read from the machine: a state owes the events it still
    needs to reach a final (``_events_to_final``), so a chain written as ``Existence(last)`` plus
    ``Precedence`` pairs pays at every step although no clause alone owes an event. A task without
    a final counts every clause alone and aims at the states where no clause is pending. A clause
    counted alone owes the longest path its own DFA still has to an accepting state (see
    ``_steps_to_accept``), times its chain weight (see ``_chain_weights``): a rule that hands off
    to another is worth the chain behind it. Soft clauses are always counted that way, on top of
    the hard stages. A state owes the sum, and finals owe nothing. A soft clause that a step
    breaks pays nothing on that step, so the break is never refunded by the stages the clause
    owed; the loops that remain sum to 0 or less, so nothing can be farmed. An edge into a state
    that reaches no target pays no progress. An edge into the well takes back the net progress
    since the start, never more (the potential of its source minus the start's, at most 0): a
    penalty already given is never paid back as a reward, and one given after some progress (a
    ``Response`` trigger) cancels that progress. So a hard break totals the same whatever was
    collected before it.
    """
    inner = [edge for edge in edges if edge.destination != _WELL]
    marks = intersection.marks
    targets = finals or {
        state for state, states in marks.items() if ProgressMark.PENDING not in states
    }
    reachable = _reaching(_graph(marks, inner), targets)
    owed = {
        state: (0,) * len(steps) if state in finals else steps
        for state, steps in intersection.open_steps.items()
    }
    events = _events_to_final(inner, finals) if finals else {}
    counted = soft_clauses if finals else range(len(owed[intersection.initial]))

    def paid_stages(edge: _Edge) -> int:
        broken = intersection.breaks.get(edge, ())
        clause_stages = sum(
            before - after
            for clause, (before, after, mark) in enumerate(
                zip(owed[edge.source], owed[edge.destination], marks[edge.destination], strict=True)
            )
            if clause in counted and mark is not ProgressMark.VIOLATED and clause not in broken
        )
        return clause_stages + events.get(edge.source, 0) - events.get(edge.destination, 0)

    potential = {
        state: events.get(state, 0) + sum(steps[clause] for clause in counted)
        for state, steps in owed.items()
    }
    pays = {
        edge: Configuration.PROGRESS_REWARD * paid_stages(edge)
        if edge.destination in reachable
        else 0.0
        for edge in inner
    }
    for edge in edges:
        if edge.destination == _WELL:
            # A hard break takes back the net progress since the start, never more.
            pays[edge] = Configuration.PROGRESS_REWARD * min(
                0, potential[edge.source] - potential[intersection.initial]
            )
    return pays


# ======================================================================================
#                 Step 3 · RM refinement: RM validation (the loop check)
# ======================================================================================


def _has_rewarding_loop(machine: RewardMachineStructure) -> bool:
    """Bellman-Ford on the undiscounted rewards: a gain still growing after n rounds is a loop."""
    gain = dict.fromkeys(machine.states, 0.0)
    for _ in machine.states:
        improved = False
        for transition in machine.transitions:
            candidate = gain[transition.source] + transition.reward
            if candidate > gain[transition.destination] + _EPSILON:
                gain[transition.destination] = candidate
                improved = True
        if not improved:
            return False
    return True


# ======================================================================================
#                 Step 3 · RM refinement: RM simplification (minimisation)
# ======================================================================================


def _merge_equivalent(
    initial: str,
    rewarded: Sequence[tuple[_Edge, float]],
    intersection: _Intersection,
    finals: set[str],
    soft_clauses: Sequence[int],
) -> tuple[str, list[tuple[_Edge, float]]]:
    """Merge the states that no sequence of steps tells apart; return the start and the edges.

    Partition refinement, Mealy-style because the pay sits on the transitions: two states are one
    when, on every full valuation of the propositions, they pay the same and go to states that
    are one, and they carry the same end facts: both final, both the well, or the same ``_owed``
    stages (what the end judgment and the end penalty read). A state with no matching edge stays
    and pays 0, as the runtime does. The first state of each block stands in for it; the others
    and their edges are dropped.
    shortcut: the valuations are enumerated, so the cost doubles with each proposition (with 12
    propositions the build went from 22.6 s to 45.7 s), upgrade to a symbolic walk of the guards
    when a machine needs many more.
    """
    same = _stand_ins(rewarded, intersection, finals, soft_clauses)
    merged = [
        (edge._replace(destination=same[edge.destination]), reward)
        for edge, reward in rewarded
        if same[edge.source] == edge.source
    ]
    return same[initial], merged


def _stand_ins(
    rewarded: Sequence[tuple[_Edge, float]],
    intersection: _Intersection,
    finals: set[str],
    soft_clauses: Sequence[int],
) -> dict[str, str]:
    """Map each state to the first state it cannot be told apart from (itself when none)."""
    rows = _step_rows(rewarded, sorted(intersection.alphabet))
    facts: dict[object, int] = {}
    block = {}
    for state in rows:
        end_fact = (
            "final"
            if state in finals
            else "well"
            if state == _WELL
            else _owed(intersection.open_steps[state], soft_clauses)
        )
        block[state] = facts.setdefault(end_fact, len(facts))

    while True:
        signatures: dict[tuple, int] = {}
        refined = {
            state: signatures.setdefault(
                (block[state], tuple((block[destination], reward) for destination, reward in row)),
                len(signatures),
            )
            for state, row in rows.items()
        }
        if len(signatures) == len(set(block.values())):
            break
        block = refined

    first: dict[int, str] = {}
    return {state: first.setdefault(block[state], state) for state in rows}


def _step_rows(
    rewarded: Sequence[tuple[_Edge, float]], alphabet: Sequence[str]
) -> dict[str, list[tuple[str, float]]]:
    """Per state, where each full valuation of ``alphabet`` leads and what it pays.

    A valuation that no edge matches stays and pays 0, as the runtime does.
    """
    outgoing = defaultdict(list)
    for edge, reward in rewarded:
        outgoing[edge.source].append(
            (parse_boolean_guard(edge.guard, alphabet), edge.destination, reward)
        )
    states = dict.fromkeys(name for edge, _ in rewarded for name in (edge.source, edge.destination))
    valuations = [
        dict(zip(alphabet, values, strict=True))
        for values in itertools.product((False, True), repeat=len(alphabet))
    ]
    return {
        state: [
            next(
                (
                    (destination, reward)
                    for guard, destination, reward in outgoing[state]
                    if evaluate_boolean_guard(guard, valuation)
                ),
                (state, 0.0),
            )
            for valuation in valuations
        ]
        for state in states
    }


# ======================================================================================
#                                        OUTPUT
# ======================================================================================


def _structure(
    initial: str,
    rewarded: Sequence[tuple[_Edge, float]],
    finals: set[str],
    intersection: _Intersection,
    soft_clauses: Sequence[int],
) -> RewardMachineStructure:
    """Merge the finals into one node, number the states breadth first, drop implicit loops.

    The machine also gets its end judgment, read from the numbered states.
    """
    merged = [
        (
            edge._replace(destination=_FINAL if edge.destination in finals else edge.destination),
            reward,
        )
        for edge, reward in rewarded
    ]
    outgoing = defaultdict(list)
    for edge, _ in merged:
        outgoing[edge.source].append(edge)

    numbers = {initial: 0}
    queue = deque([initial])
    while queue:
        for edge in sorted(outgoing[queue.popleft()], key=lambda item: item.guard):
            if edge.destination not in numbers:
                numbers[edge.destination] = len(numbers)
                queue.append(edge.destination)

    transitions = sorted(
        (
            Transition(numbers[edge.source], numbers[edge.destination], (edge.guard,), reward)
            for edge, reward in merged
            if edge.source != edge.destination or reward != 0
        ),
        key=lambda item: (item.source, item.condition),
    )
    return RewardMachineStructure(
        states=tuple(range(len(numbers))),
        initial_state=0,
        final_state=numbers.get(_FINAL),
        rejecting_states=(numbers[_WELL],) if _WELL in numbers else (),
        transitions=tuple(transitions),
        judgment=_end_judgment(numbers, intersection, soft_clauses),
    )


def _owed(steps: tuple[int, ...], soft_clauses: Sequence[int]) -> tuple[int, int]:
    """The hard and soft stages a state still owes, two totals summed over the clauses.

    ``steps`` is one intersection state's ``open_steps``. The end judgment and the end penalty on
    the edges into the well both penalise by this count, not by the clauses still open. The
    progress pay counts the soft stages of it, and every clause when the machine has no final;
    with a final, the hard stages are paid through events (``_events_to_final``), not through
    ``_owed``.
    """
    soft = sum(steps[clause] for clause in soft_clauses)
    return sum(steps) - soft, soft


def _end_judgment(
    numbers: dict[str, int], intersection: _Intersection, soft_clauses: Sequence[int]
) -> EndJudgment:
    """Split the numbered states into accepting ones and ones that still owe stages.

    A state is accepting when it owes nothing, that is, no clause is pending. A soft rule broken
    for good was paid when it broke, so it counts as kept; the well and the final are in neither
    list. In a machine with a final every other state has a hard clause open (the goal or a hard
    rule), so none accepts.
    """
    accepting: list[int] = []
    pending: list[tuple[int, int, int]] = []
    for state, number in numbers.items():
        if state in {_WELL, _FINAL}:
            continue
        hard, soft = _owed(intersection.open_steps[state], soft_clauses)
        if hard or soft:
            pending.append((number, hard, soft))
        else:
            accepting.append(number)
    return EndJudgment(
        tuple(accepting),
        tuple(pending),
        Configuration.HARD_FAILED_REWARD,
        Configuration.SOFT_FAILED_REWARD,
    )


# ======================================================================================
#                                        GRAPHS
# ======================================================================================


def _graph(nodes: Iterable[str], edges: Iterable[tuple[str, str, str]]) -> nx.DiGraph:
    """The directed graph of ``(source, guard, destination)`` edges plus the given ``nodes``."""
    graph = nx.DiGraph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from((source, destination) for source, _, destination in edges)
    return graph


def _reaching(graph: nx.DiGraph, targets: set[str]) -> set[str]:
    """The targets and every node with a path to one of them."""
    return targets.union(*(nx.ancestors(graph, target) for target in targets))
