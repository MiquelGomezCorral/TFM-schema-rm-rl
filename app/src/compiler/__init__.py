"""Formal Reward Machine compilation pipeline."""

from .critic_clues import critic_clues
from .pipeline import (
    CompilationResult,
    FormulaClause,
    TaskClauses,
    build_compilation_result,
    map_to_ltlf,
    translate_formulas,
)
from .reward_machine import evaluate_boolean_guard, fewest_true, parse_boolean_guard
from .rm_format import (
    PaperRewardMachine,
    RuntimeTransition,
    RuntimeValidationError,
    compiler_machine_to_paper,
    machine_too_large,
    machine_view,
    machine_view_note,
    paper_to_structure,
    parse_paper_reward_machine,
    parse_reward_machine,
    serialize_paper_reward_machine,
    serialize_reward_machine,
)
from .rm_refinement import RewardSwitches
