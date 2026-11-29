"""Clause generation and deterministic Reward Machine compilation."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from flat_tool import compile_dfa

from src.config import Configuration, PriorityLevel
from src.engines.structured import GeneratorClause
from src.models import EnvironmentDescription

from .ltlf import to_flat_syntax
from .reward_machine import RewardMachineStructure
from .rm_format import serialize_reward_machine
from .rm_refinement import RefinementResult, RewardSwitches, build_reward_machine


@dataclass(frozen=True)
class FormulaClause:
    """One critic-validated atomic requirement from normalized language through LTLf."""

    normalized_clause: str
    pattern: str
    propositions: tuple[str, ...]
    priority: PriorityLevel
    ltlf_formula: str


@dataclass(frozen=True)
class TaskClauses:
    """One natural-language task and its conjunctive clauses."""

    task: str
    clauses: tuple[FormulaClause, ...]


@dataclass(frozen=True)
class CompilationResult:
    """Complete in-memory result of a critic-accepted compilation."""

    environment: EnvironmentDescription
    task_clauses: TaskClauses
    reward_machine: RewardMachineStructure
    text: str
    warnings: tuple[str, ...] = ()
    state_descriptions: tuple[str, ...] = ()
    labeling_source: str = ""
    labeling_attempts: tuple[dict[str, object], ...] = ()
    embeddings: dict[str, list[float]] = field(default_factory=dict)
    embedding_settings: dict[str, object] = field(default_factory=dict)
    embedding_texts: dict[str, str] = field(default_factory=dict)
    embedding_path: Path | None = None
    bundle_path: Path | None = None


def map_to_ltlf(task: str, generator_clauses: Sequence[GeneratorClause]) -> TaskClauses:
    """Build deterministic DECLARE and LTLf clauses from the Generator's validated clauses."""
    clauses = tuple(
        FormulaClause(
            normalized_clause=generator_clause.normalized_clause,
            pattern=generator_clause.pattern,
            propositions=generator_clause.propositions,
            priority=generator_clause.priority,
            ltlf_formula=to_flat_syntax(generator_clause.template.to_ltlf()),
        )
        for generator_clause in generator_clauses
    )
    return TaskClauses(task=task.strip(), clauses=clauses)


def translate_formulas(task_clauses: TaskClauses, CONFIG: Configuration) -> tuple[dict, ...]:
    """Compile each accepted LTLf clause into one FL-AT/MONA DFA."""
    return tuple(
        compile_dfa(clause.ltlf_formula, mona_executable=CONFIG.mona_executable)
        for clause in task_clauses.clauses
    )


def build_compilation_result(
    environment: EnvironmentDescription,
    task_clauses: TaskClauses,
    dfas: Sequence[dict],
    switches: RewardSwitches | None = None,
) -> CompilationResult:
    """Build and serialize a task-specific Reward Machine from compiled DFAs.

    ``switches`` says which reward parts it pays; without them the ``Configuration`` class
    defaults apply.
    """
    soft = [clause.priority is PriorityLevel.SOFT for clause in task_clauses.clauses]
    refinement = build_reward_machine(dfas, soft, switches)
    return CompilationResult(
        environment=environment,
        task_clauses=task_clauses,
        reward_machine=refinement.reward_machine,
        text=serialize_reward_machine(refinement.reward_machine),
        warnings=_warnings(task_clauses, refinement),
    )


def _warnings(task_clauses: TaskClauses, refinement: RefinementResult) -> tuple[str, ...]:
    """Name what the user should know about: no hard goal, and soft clauses that pay nothing."""
    warnings = []
    if not refinement.hard_goal:
        warnings.append(
            "Rule-only task: no hard goal clause, so the machine has no final state; "
            "progress is paid toward the states where no clause is pending, and episodes end "
            "on a well, the environment's end, or the time limit"
        )
    for index in refinement.inert_soft_clauses:
        clause = task_clauses.clauses[index]
        name = f"{clause.pattern}({', '.join(clause.propositions)})"
        warnings.append(f"Soft clause {name} has no reward effect")
    return tuple(warnings)
