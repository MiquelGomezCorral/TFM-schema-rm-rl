"""External LLM engines of the compiler's roles."""

from .errors import (
    CONTEXT_EXCEEDED,
    ContextExceededError,
    CriticUnavailableError,
    CriticValidationError,
    ImmediateEngineError,
    ProposalValidationError,
    RetryableEngineError,
    RunCancelled,
    retry_critic,
)
from .generic_engine import GenericEngine
from .provider_engines import AntigravityEngine, LocalEngine, OpenAIEngine, OpenCodeEngine
from .structured import (
    STATE_FINAL,
    STATE_IN_PROGRESS,
    STATE_REJECTING,
    CriticResult,
    GeneratorClause,
)
