"""The shared ARM-FM two-section Reward Machine text format.

The compiler writes this format and the ARM-FM runtime reads it, so it lives below both:
``src.arm_fm`` imports it, and it never imports ``src.arm_fm``.
"""

import math
import re
from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from src.config import Configuration

from .reward_machine import (
    EndJudgment,
    RewardMachineStructure,
    Transition,
    parse_boolean_guard,
    states_without_path_to_final,
)

_TRANSITION = re.compile(r"^\(\s*([^,]+?)\s*,\s*(.+?)\s*\)\s*->\s*(\S+)\s*$")
_REWARD = re.compile(
    r"^\(\s*([^,]+?)\s*,\s*(.+?)\s*,\s*([^,]+?)\s*\)\s*->\s*"
    r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)\s*$"
)
_IDENTIFIER = re.compile(r"[a-z_][a-z0-9_]*", re.IGNORECASE)
_STATE_NUMBER = re.compile(r"^u(\d+)$", re.IGNORECASE)
_HEADER_LINE = re.compile(r"([A-Z_]+):\s*(.*)")
_PENDING_ROW = re.compile(r"^(\S+?)\s*:\s*hard\s+(\d+)\s*,\s*soft\s+(\d+)$")
# The headers and the section that only a machine with an end judgment carries.
_JUDGMENT_PARTS = {
    "ACCEPTING_STATES",
    "HARD_FAILED_REWARD",
    "SOFT_FAILED_REWARD",
    "PENDING_PROMISES",
}
# The serialized text's tables: a machine view counts their rows instead of listing them.
TRANSITION_HEADING = "TRANSITION_FUNCTION:"
REWARD_HEADING = "REWARD_FUNCTION:"
PENDING_HEADING = "PENDING_PROMISES:"
_TABLE_HEADINGS = (TRANSITION_HEADING, REWARD_HEADING, PENDING_HEADING)
_CONJUNCT = re.compile(r"\s*(!?)\s*([a-z_][a-z0-9_]*)\s*", re.IGNORECASE)
_GUARD_WORDS = ("true", "false", "else")
_VIEW_NAMES = 12
# How many states a view lists (a line is about 150 characters, so this is about 45k), and how
# many steps of a path it shows.
_VIEW_STATES = 300
_VIEW_PATH = 4


class RuntimeValidationError(ValueError):
    """A paper-format RM or valuation violates the runtime contract."""


@dataclass(frozen=True)
class RuntimeTransition:
    """One ordered transition in the paper's string-state format."""

    source: str
    condition: str
    destination: str
    reward: float = 0.0

    @property
    def is_else(self) -> bool:
        return self.condition.strip().lower() == "else"


@dataclass(frozen=True)
class PaperRewardMachine:
    """A paper-style RM with optional, possibly multiple final states and rejecting states.

    Both kinds end an episode. A final state accepts the task. With an ``EndJudgment``, an episode
    the environment ends elsewhere pays the failed rewards of the promises open there, and one
    ended in an accepting state (a machine with no final has them) counts as accepted. Paper RMs
    declare no rejecting state.
    """

    states: tuple[str, ...]
    initial_state: str
    transitions: tuple[RuntimeTransition, ...]
    final_states: tuple[str, ...] = ()
    propositions: tuple[str, ...] = ()
    default_reward: float | None = None
    rejecting_states: tuple[str, ...] = ()
    judgment: EndJudgment | None = None

    def __post_init__(self) -> None:
        states = tuple(str(state) for state in self.states)
        finals = tuple(self.final_states)
        rejecting = tuple(self.rejecting_states)
        _check_states(states, self.initial_state, finals, rejecting)
        _check_judgment(states, finals, rejecting, self.judgment)
        _check_transitions(self.transitions, set(states))
        _check_default_reward(self.default_reward)
        proposition_names = tuple(self.propositions) or _guard_propositions(self.transitions)
        _check_guards(self.transitions, proposition_names)
        object.__setattr__(self, "states", states)
        object.__setattr__(self, "final_states", finals)
        object.__setattr__(self, "rejecting_states", rejecting)
        object.__setattr__(self, "propositions", proposition_names)

    @property
    def used_propositions(self) -> tuple[str, ...]:
        """The propositions the guards mention, in ``propositions`` order: all a labeling must cover."""
        mentioned = set(_guard_propositions(self.transitions))
        return tuple(name for name in self.propositions if name.lower() in mentioned)


def _check_states(
    states: tuple[str, ...],
    initial_state: str,
    finals: tuple[str, ...],
    rejecting: tuple[str, ...],
) -> None:
    if not states or len(set(states)) != len(states):
        raise RuntimeValidationError("Reward Machine states must be nonempty and unique")
    if initial_state not in states:
        raise RuntimeValidationError("Reward Machine initial state is not declared")
    if not set(finals) <= set(states):
        raise RuntimeValidationError("Reward Machine final state is not declared")
    if not set(rejecting) <= set(states):
        raise RuntimeValidationError("Reward Machine rejecting state is not declared")
    if set(finals) & set(rejecting):
        raise RuntimeValidationError("A Reward Machine state cannot be both final and rejecting")


def _check_judgment(
    states: tuple[str, ...],
    finals: tuple[str, ...],
    rejecting: tuple[str, ...],
    judgment: EndJudgment | None,
) -> None:
    """Every state but the final and rejecting ones is accepting or has promises open, never both."""
    if judgment is None:
        return
    accepting = set(judgment.accepting)
    pending = {state for state, _, _ in judgment.pending}
    listed = accepting | pending
    ended = set(finals) | set(rejecting)
    if listed - set(states):
        raise RuntimeValidationError(
            f"ACCEPTING_STATES or PENDING_PROMISES names an unknown state: {sorted(listed - set(states))[0]}"
        )
    if listed & ended:
        raise RuntimeValidationError("A final or rejecting state cannot be accepting or pending")
    if accepting & pending:
        raise RuntimeValidationError(
            f"State {sorted(accepting & pending)[0]} is both accepting and pending"
        )
    if finals and accepting:
        raise RuntimeValidationError("A machine with a final state has no accepting states")
    if unlisted := set(states) - ended - listed:
        raise RuntimeValidationError(
            f"State {sorted(unlisted)[0]} is in neither ACCEPTING_STATES nor PENDING_PROMISES"
        )


def _check_transitions(transitions: Sequence[RuntimeTransition], declared: set[str]) -> None:
    for transition in transitions:
        if transition.source not in declared or transition.destination not in declared:
            raise RuntimeValidationError("Transition references an undeclared state")
        if not math.isfinite(float(transition.reward)):
            raise RuntimeValidationError("Transition rewards must be finite")


def _check_default_reward(default_reward: float | None) -> None:
    if default_reward is not None and (
        not math.isfinite(float(default_reward)) or float(default_reward) != 0
    ):
        raise RuntimeValidationError("Default reward must be zero when declared")


def _check_guards(transitions: Sequence[RuntimeTransition], propositions: tuple[str, ...]) -> None:
    if len(set(propositions)) != len(propositions):
        raise RuntimeValidationError("Reward Machine propositions must be unique")
    for transition in transitions:
        if not transition.is_else:
            try:
                parse_boolean_guard(transition.condition, propositions)
            except ValueError as error:
                raise RuntimeValidationError(str(error)) from error


# ======================================================================================
#                                   COMPILER ADAPTERS
# ======================================================================================


def serialize_reward_machine(reward_machine: RewardMachineStructure) -> str:
    """Serialize compiler states in the shared ARM-FM two-section format."""
    return serialize_paper_reward_machine(compiler_machine_to_paper(reward_machine, ()))


def parse_reward_machine(text: str) -> RewardMachineStructure:
    """Read ARM-FM text, including explicit self-loops and ``else`` fallback rows."""
    machine = parse_paper_reward_machine(text)
    if len(machine.final_states) > 1:
        raise ValueError("Compiler Reward Machine imports allow at most one FINAL_STATES entry")
    if machine.initial_state in machine.final_states:
        raise ValueError("Initial and final states must differ")
    if machine.initial_state in machine.rejecting_states:
        raise ValueError("Initial and rejecting states must differ")
    return paper_to_structure(machine)


# ======================================================================================
#                                   PARSE AND SERIALIZE
# ======================================================================================


def parse_paper_reward_machine(
    text: str,
    *,
    propositions: Sequence[str] = (),
    final_states: Sequence[str] = (),
    require_final_states: bool = False,
) -> PaperRewardMachine:
    """Parse separate ``TRANSITION_FUNCTION`` and ``REWARD_FUNCTION`` sections."""
    if not isinstance(text, str):
        raise RuntimeValidationError("Reward Machine content must be text")
    sections = _split_sections(text)
    required = {"STATES", "INITIAL_STATE", "TRANSITION_FUNCTION", "REWARD_FUNCTION"}
    missing = required - sections.keys()
    if missing:
        raise RuntimeValidationError(
            f"Reward Machine is missing section(s): {', '.join(sorted(missing))}"
        )
    states = _parse_names(sections["STATES"], "state")
    initial = sections["INITIAL_STATE"].strip()
    if initial not in states:
        raise RuntimeValidationError("Reward Machine initial state is not declared")
    parsed_finals = tuple(final_states) or _parse_names(
        sections.get("FINAL_STATES", sections.get("FINAL_STATE", "")), "final state"
    )
    if require_final_states and ("FINAL_STATES" not in sections or not parsed_finals):
        raise RuntimeValidationError("Reward Machine must declare FINAL_STATES")
    rejecting = _parse_names(sections.get("REJECTING_STATES", ""), "rejecting state")
    default_reward = _parse_default_reward(sections.get("DEFAULT_REWARD"))
    transitions = _parse_transitions(sections["TRANSITION_FUNCTION"], states)
    rewards = _parse_rewards(sections["REWARD_FUNCTION"])
    return PaperRewardMachine(
        states=states,
        initial_state=initial,
        transitions=_with_rewards(transitions, rewards),
        final_states=parsed_finals,
        propositions=tuple(propositions),
        default_reward=default_reward,
        rejecting_states=rejecting,
        judgment=_parse_judgment(sections),
    )


def _parse_judgment(sections: Mapping[str, str]) -> EndJudgment | None:
    """The end judgment, switched on by PENDING_PROMISES; missing values take the defaults."""
    if not _JUDGMENT_PARTS & sections.keys():
        return None
    if "PENDING_PROMISES" not in sections:
        raise RuntimeValidationError("End-judgment lines need a PENDING_PROMISES section")
    return EndJudgment(
        accepting=_parse_names(sections.get("ACCEPTING_STATES", ""), "accepting state"),
        pending=_parse_pending(sections["PENDING_PROMISES"]),
        hard_failed_reward=_parse_header_reward(
            "HARD_FAILED_REWARD",
            sections.get("HARD_FAILED_REWARD"),
            Configuration.HARD_FAILED_REWARD,
        ),
        soft_failed_reward=_parse_header_reward(
            "SOFT_FAILED_REWARD",
            sections.get("SOFT_FAILED_REWARD"),
            Configuration.SOFT_FAILED_REWARD,
        ),
    )


def _parse_pending(section: str) -> tuple[tuple[str, int, int], ...]:
    rows: list[tuple[str, int, int]] = []
    seen: set[str] = set()
    for line_number, line in _content_lines(section):
        match = _PENDING_ROW.fullmatch(line)
        if match is None:
            raise RuntimeValidationError(f"Malformed pending promises row on line {line_number}")
        state, hard, soft = match.group(1), int(match.group(2)), int(match.group(3))
        if state in seen:
            raise RuntimeValidationError(f"Duplicate pending promises row on line {line_number}")
        seen.add(state)
        rows.append((state, hard, soft))
    return tuple(rows)


def _parse_transitions(section: str, states: tuple[str, ...]) -> list[RuntimeTransition]:
    transitions: list[RuntimeTransition] = []
    seen: set[tuple[str, str]] = set()
    for line_number, line in _content_lines(section):
        match = _TRANSITION.fullmatch(line)
        if match is None:
            raise RuntimeValidationError(f"Malformed transition on line {line_number}")
        source, condition, destination = (part.strip() for part in match.groups())
        if source not in states or destination not in states:
            raise RuntimeValidationError(
                f"Transition on line {line_number} references an undeclared state"
            )
        key = (source, condition.lower())
        if key in seen:
            raise RuntimeValidationError(f"Duplicate transition on line {line_number}")
        seen.add(key)
        transitions.append(RuntimeTransition(source, condition, destination))
    return transitions


def _parse_rewards(section: str) -> dict[tuple[str, str, str], float]:
    rewards: dict[tuple[str, str, str], float] = {}
    for line_number, line in _content_lines(section):
        match = _REWARD.fullmatch(line)
        if match is None:
            raise RuntimeValidationError(f"Malformed reward on line {line_number}")
        source, condition, destination, raw_reward = (part.strip() for part in match.groups())
        key = (source, condition.lower(), destination)
        if key in rewards:
            raise RuntimeValidationError(f"Duplicate reward on line {line_number}")
        rewards[key] = _finite_reward(raw_reward, line_number)
    return rewards


def _with_rewards(
    transitions: Sequence[RuntimeTransition],
    rewards: Mapping[tuple[str, str, str], float],
) -> tuple[RuntimeTransition, ...]:
    """Attach each reward row to its transition; a reward without a transition is an error."""
    transition_keys = {
        (item.source, item.condition.lower(), item.destination) for item in transitions
    }
    unknown_rewards = set(rewards) - transition_keys
    if unknown_rewards:
        source, condition, destination = sorted(unknown_rewards)[0]
        raise RuntimeValidationError(
            f"Reward refers to nonexistent transition ({source}, {condition}, {destination})"
        )
    return tuple(
        RuntimeTransition(
            item.source,
            item.condition,
            item.destination,
            rewards.get((item.source, item.condition.lower(), item.destination), 0.0),
        )
        for item in transitions
    )


def _state_order(name: str) -> tuple[int, int, str]:
    """Order ``u<N>`` states numerically, keeping other names last and alphabetical."""
    match = _STATE_NUMBER.fullmatch(name)
    if match is None:
        return (1, 0, name)
    return (0, int(match.group(1)), name)


def _ordered_states(machine: PaperRewardMachine) -> tuple[str, ...]:
    """Sort the declared states so the ``STATES`` header reads ``u0, u1, u2, …``."""
    return tuple(sorted(machine.states, key=_state_order))


def _transitions_by_source(
    machine: PaperRewardMachine,
    states: tuple[str, ...],
) -> tuple[RuntimeTransition, ...]:
    """Group transitions under their source state, in ``states`` order."""
    position = {name: index for index, name in enumerate(states)}
    return tuple(
        sorted(
            machine.transitions,
            key=lambda item: position.get(item.source, len(position)),
        )
    )


def serialize_paper_reward_machine(machine: PaperRewardMachine) -> str:
    """Serialize a paper-style RM, retaining zero-reward state-changing edges."""
    states = _ordered_states(machine)
    transitions = _transitions_by_source(machine, states)
    lines = [
        "REWARD_MACHINE:",
        f"STATES: {', '.join(states)}",
        f"INITIAL_STATE: {machine.initial_state}",
    ]
    lines.append(
        "FINAL_STATES:" + (f" {', '.join(machine.final_states)}" if machine.final_states else "")
    )
    if machine.rejecting_states:
        lines.append(f"REJECTING_STATES: {', '.join(machine.rejecting_states)}")
    judgment = machine.judgment
    if judgment is not None:
        lines.append(
            "ACCEPTING_STATES:"
            + (f" {', '.join(map(str, judgment.accepting))}" if judgment.accepting else "")
        )
    if machine.default_reward is not None:
        lines.append(f"DEFAULT_REWARD: {_format_reward(machine.default_reward)}")
    if judgment is not None:
        lines.append(f"HARD_FAILED_REWARD: {_format_reward(judgment.hard_failed_reward)}")
        lines.append(f"SOFT_FAILED_REWARD: {_format_reward(judgment.soft_failed_reward)}")
    lines.append(TRANSITION_HEADING)
    lines.extend(f"({item.source}, {item.condition}) -> {item.destination}" for item in transitions)
    lines.append(REWARD_HEADING)
    lines.extend(
        f"({item.source}, {item.condition}, {item.destination}) -> {_format_reward(item.reward)}"
        for item in transitions
        if item.reward != 0
    )
    if judgment is not None:
        lines.append(PENDING_HEADING)
        lines.extend(f"{state}: hard {hard}, soft {soft}" for state, hard, soft in judgment.pending)
    return "\n".join(lines) + "\n"


# ======================================================================================
#                                      PROMPT VIEW
# ======================================================================================


def machine_too_large(text: str) -> bool:
    """Whether a machine's text is above ``Configuration.MACHINE_PROMPT_MAX_CHARS``.

    The tables grow with the intersection of the clause automata, so a prompt cannot carry them
    whole: it reads ``machine_view``, a state list in place of the tables.
    """
    return len(text) > Configuration.MACHINE_PROMPT_MAX_CHARS


def machine_view_note(text: str) -> str:
    """Tell the user that the prompts read a state list instead of this machine's text."""
    return (
        f"the machine text is {len(text)} characters, over {Configuration.MACHINE_PROMPT_MAX_CHARS}: "
        "the critic and the other prompts read a list of its states, not the machine text"
    )


def machine_view(text: str, states: Sequence[str] | None = None) -> str:
    """Return the machine text a prompt carries: whole, or a state list when it is too large.

    The view keeps the header lines (initial, final and rejecting states, the end penalties), each
    cut to its first names and their total, replaces each table by its row count, and lists the
    states one per line (``_state_lines``): ``states``, or the first ``_VIEW_STATES`` of the
    machine.
    """
    if not machine_too_large(text):
        return text

    header: list[str] = []
    tables: dict[str, list[str]] = {}
    rows = None
    for line in text.splitlines():
        if line in _TABLE_HEADINGS:
            rows = tables.setdefault(line, [])
        elif rows is None:
            header.append(line)
        elif line.strip():
            rows.append(line)

    fields = {key: value.strip() for key, _, value in (line.partition(":") for line in header)}
    every = _names(fields.get("STATES", ""))
    listed = every[:_VIEW_STATES] if states is None else states
    note = (
        "(Summary: the tables are too large to list, each is replaced by its row count. "
        "STATE_LIST has one line per state: its role, the stages it still owes when the machine "
        "says so, and the shortest path of events from the start that reaches it (`a + b`: both "
        "on one step; `... then`: earlier steps cut; `guard over a, b`: a guard that is not a "
        "plain conjunction). A path is one way in, so claim only what holds on every way in.)"
    )
    counts = [
        f"{heading} {len(rows)} {'row' if len(rows) == 1 else 'rows'}, not listed"
        for heading, rows in tables.items()
    ]
    unlisted = len(every) - _VIEW_STATES
    more = [f"({unlisted} more {'state' if unlisted == 1 else 'states'} not listed)"]
    return (
        "\n".join(
            [
                *map(_cut_names, header),
                note,
                *counts,
                "STATE_LIST:",
                *_state_lines(listed, fields, tables),
                *(more if states is None and len(every) > _VIEW_STATES else ()),
            ]
        )
        + "\n"
    )


def _state_lines(
    listed: Sequence[str], fields: Mapping[str, str], tables: Mapping[str, Sequence[str]]
) -> list[str]:
    """One line per state: its role, the stages it still owes, and a shortest way in.

    The roles come from the header lines and the owed stages from the end judgment (a machine
    without one lists none). The way in is the first path a breadth-first walk from the start
    finds: the events true on each step.
    """
    initial = fields.get("INITIAL_STATE", "")
    role = {
        **dict.fromkeys(
            _names(fields.get("REJECTING_STATES", "")), "well: a hard rule is broken for good"
        ),
        **dict.fromkeys(
            _names(fields.get("FINAL_STATES", "")), "final: every hard goal is reached"
        ),
        initial: "start",
    }
    owes = dict.fromkeys(_names(fields.get("ACCEPTING_STATES", "")), "owes nothing")
    for row in tables.get(PENDING_HEADING, ()):
        if match := _PENDING_ROW.fullmatch(row):
            owes[match[1]] = f"owes {match[2]} hard and {match[3]} soft stages"
    entry = _entries(initial, tables.get(TRANSITION_HEADING, ()))

    lines = []
    for state in listed:
        facts = [role.get(state, "in progress"), owes.get(state)]
        if state != initial:
            facts.append(_way_in(state, entry))
        lines.append(f"{state}: {'; '.join(filter(None, facts))}")
    return lines


def _entries(initial: str, transitions: Sequence[str]) -> dict[str, tuple[str, str] | None]:
    """Walk the transition rows breadth first from ``initial``.

    Maps each state the walk reaches to the state before it and the events of that step; the
    start maps to ``None``.
    """
    outgoing: dict[str, list[tuple[str, str]]] = {}
    for row in transitions:
        if match := _TRANSITION.fullmatch(row):
            outgoing.setdefault(match[1], []).append((match[2], match[3]))

    entry: dict[str, tuple[str, str] | None] = {initial: None}
    queue = deque([initial])
    while queue:
        source = queue.popleft()
        for guard, destination in outgoing.get(source, ()):
            if destination not in entry:
                entry[destination] = (source, _events(guard))
                queue.append(destination)
    return entry


def _way_in(state: str, entry: Mapping[str, tuple[str, str] | None]) -> str:
    """The last ``_VIEW_PATH`` steps of the first path from the start to ``state``."""
    if state not in entry:
        return "not reachable from the start"
    steps: list[str] = []
    while entry[state] is not None and len(steps) < _VIEW_PATH:
        state, events = entry[state]
        steps.append(events)
    cut = "... then " if entry[state] is not None else ""
    return f"shortest path from the start: {cut}{' then '.join(reversed(steps))}"


def _events(guard: str) -> str:
    """The events a guard needs, for a path step.

    A conjunction lists the names not under a negation (``a + b``: both on one step). Any other
    guard lists every name it mentions, behind ``guard over``, since its truth is not a list.
    """
    parts = [_CONJUNCT.fullmatch(part) for part in guard.split("&")]
    if all(parts):
        names = [part[2] for part in parts if not part[1] and part[2].lower() not in _GUARD_WORDS]
        return " + ".join(dict.fromkeys(names)) or "no event"
    names = [name for name in _IDENTIFIER.findall(guard) if name.lower() not in _GUARD_WORDS]
    return f"guard over {', '.join(dict.fromkeys(names))}"


def _names(value: str) -> list[str]:
    """The names of a ``KEY: a, b, c`` header value."""
    return [name.strip() for name in value.split(",") if name.strip()]


def _cut_names(line: str) -> str:
    """Cut a ``KEY: a, b, c`` header line to its first names and the total."""
    key, _, value = line.partition(":")
    names = [name.strip() for name in value.split(",")]
    if len(names) <= _VIEW_NAMES:
        return line
    return f"{key}: {', '.join(names[:_VIEW_NAMES])}, ... ({len(names)} in all)"


def compiler_machine_to_paper(
    reward_machine: object,
    propositions: Sequence[str],
) -> PaperRewardMachine:
    """Adapt the existing numeric compiler result without rebuilding its topology."""
    states = tuple(reward_machine.states)
    state_names = {state: f"u{index}" for index, state in enumerate(states)}
    transitions = []
    for item in reward_machine.transitions:
        condition = " & ".join(item.condition) if item.condition else "true"
        transitions.append(
            RuntimeTransition(
                state_names[item.source],
                condition,
                state_names[item.destination],
                float(item.reward),
            )
        )
    final_state = reward_machine.final_state
    return PaperRewardMachine(
        states=tuple(state_names[state] for state in states),
        initial_state=state_names[reward_machine.initial_state],
        transitions=tuple(transitions),
        final_states=() if final_state is None else (state_names[final_state],),
        propositions=tuple(propositions),
        default_reward=0.0,
        rejecting_states=tuple(state_names[state] for state in reward_machine.rejecting_states),
        judgment=_rename_judgment(reward_machine.judgment, state_names),
    )


def paper_to_structure(machine: PaperRewardMachine) -> RewardMachineStructure:
    """Convert a parsed paper Reward Machine into the compiler's numeric structure."""
    if len(machine.final_states) > 1:
        raise ValueError("The graph renderer allows at most one FINAL_STATES entry")

    names = list(machine.states)
    index = {name: position for position, name in enumerate(names)}
    final_state = index[machine.final_states[0]] if machine.final_states else None
    transitions = tuple(
        Transition(
            index[transition.source],
            index[transition.destination],
            (transition.condition,),
            transition.reward,
        )
        for transition in machine.transitions
    )
    return RewardMachineStructure(
        states=tuple(range(len(names))),
        initial_state=index[machine.initial_state],
        final_state=final_state,
        rejecting_states=_rejecting_indexes(machine, index, final_state, transitions),
        transitions=transitions,
        judgment=_rename_judgment(machine.judgment, index),
    )


def _rename_judgment(
    judgment: EndJudgment | None, names: Mapping[int | str, int | str]
) -> EndJudgment | None:
    """The same judgment with every state renamed: numbers to ``u<N>`` names or back."""
    if judgment is None:
        return None
    return replace(
        judgment,
        accepting=tuple(names[state] for state in judgment.accepting),
        pending=tuple((names[state], hard, soft) for state, hard, soft in judgment.pending),
    )


def _rejecting_indexes(
    machine: PaperRewardMachine,
    index: Mapping[str, int],
    final_state: int | None,
    transitions: Sequence[Transition],
) -> tuple[int, ...]:
    """The declared rejecting states, else the states with no path to the final one.

    Inferring needs a final state: a machine without one has nothing to be cut off from.
    """
    if machine.rejecting_states:
        return tuple(sorted(index[name] for name in machine.rejecting_states))
    if final_state is None:
        return ()
    edges = ((transition.source, transition.destination) for transition in transitions)
    return tuple(
        sorted(states_without_path_to_final(range(len(machine.states)), edges, final_state))
    )


def _split_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line_number, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if not line:
            continue
        if line.endswith(":") and line[:-1].strip().replace(" ", "_").isidentifier():
            name = line[:-1].strip().replace(" ", "_").upper()
            if name in {
                "REWARD_MACHINE",
                "REWARD_FUNCTION",
                "TRANSITION_FUNCTION",
                "PENDING_PROMISES",
            }:
                if "PENDING_PROMISES" in sections:
                    raise RuntimeValidationError("PENDING_PROMISES must follow REWARD_FUNCTION")
                current = name
                sections.setdefault(name, [])
                continue
        if current is None:
            match = _HEADER_LINE.fullmatch(line)
            if match:
                sections[match.group(1)] = [match.group(2)]
            continue
        header = _HEADER_LINE.fullmatch(line)
        if header and header.group(1) in {
            "STATES",
            "INITIAL_STATE",
            "FINAL_STATE",
            "FINAL_STATES",
            "REJECTING_STATES",
            "DEFAULT_REWARD",
            "ACCEPTING_STATES",
            "HARD_FAILED_REWARD",
            "SOFT_FAILED_REWARD",
        }:
            sections[header.group(1)] = [header.group(2)]
        else:
            sections[current].append(f"{line_number}:{line}")
    return {key: "\n".join(value).strip() for key, value in sections.items()}


def _content_lines(content: str):
    for line in content.splitlines():
        if ":" in line and line.split(":", 1)[0].isdigit():
            line_number, value = line.split(":", 1)
            yield int(line_number), value.strip()


def _parse_names(value: str, description: str) -> tuple[str, ...]:
    if not value:
        return ()
    names = tuple(item.strip() for item in value.split(",") if item.strip())
    if not names or len(names) != len(set(names)):
        raise RuntimeValidationError(f"{description.title()} list must be nonempty and unique")
    return names


def _finite_reward(value: str, line_number: int) -> float:
    try:
        reward = float(value)
    except ValueError as error:
        raise RuntimeValidationError(f"Invalid reward on line {line_number}") from error
    if not math.isfinite(reward):
        raise RuntimeValidationError(f"Reward on line {line_number} must be finite")
    return reward


def _parse_default_reward(value: str | None) -> float | None:
    if value is None:
        return None
    reward = _parse_header_reward("DEFAULT_REWARD", value, 0.0)
    if reward != 0:
        raise RuntimeValidationError("DEFAULT_REWARD must be 0")
    return reward


def _parse_header_reward(name: str, value: str | None, default: float) -> float:
    if value is None:
        return default
    try:
        reward = float(value.strip())
    except ValueError as error:
        raise RuntimeValidationError(f"Invalid {name} header") from error
    if not math.isfinite(reward):
        raise RuntimeValidationError(f"{name} must be finite")
    return reward


def _guard_propositions(transitions: Sequence[RuntimeTransition]) -> tuple[str, ...]:
    names: list[str] = []
    for transition in transitions:
        if transition.is_else:
            continue
        for name in _IDENTIFIER.findall(transition.condition.lower()):
            if name not in {"true", "false"} and name not in names:
                names.append(name)
    return tuple(names)


def _format_reward(value: float) -> str:
    return "0" if value == 0 else f"{value:g}"
