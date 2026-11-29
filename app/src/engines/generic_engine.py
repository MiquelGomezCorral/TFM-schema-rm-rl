"""Shared workflow for provider-backed structured-output engines."""

import json
from collections.abc import Callable, Mapping, Sequence
from time import sleep

from openai import BadRequestError

from src.compiler.rm_format import machine_view
from src.config import Configuration
from src.models import EnvironmentDescription
from src.prompts import read_prompt, render_prompt

from .errors import (
    CONTEXT_EXCEEDED,
    ContextExceededError,
    RetryableEngineError,
    RunCancelled,
    classify_provider_error,
)
from .structured import (
    CriticResult,
    GeneratorClause,
    clauses_schema,
    critic_schema,
    parse_clauses,
    parse_critic,
    parse_state_descriptions,
    state_descriptions_schema,
)

# ======================================================================================
#                                    SHARED WORKFLOW
# ======================================================================================

StructuredRequester = Callable[[str, str, str, dict, str], str]
TextRequester = Callable[[str, str, str], str]


def _is_context_overflow(error: BadRequestError) -> bool:
    """Tell a request larger than the context window from any other 400.

    The provider's code depends on the reasoning setting: ``context_length_exceeded`` at
    ``none``, ``invalid_request_error`` or no code at ``low``. The text names the limit
    either way, so it is matched too.
    """
    message = error.message.lower()
    return (
        error.code == "context_length_exceeded"
        or "context length" in message
        or "prompt is too long" in message
    )


class GenericEngine:
    """Shared Generator and Critic workflow for structured-output providers."""

    # Set by the pipeline so the provider retry loop stops when the client stops the run.
    should_stop: Callable[[], bool] | None = None
    # Set by the caller of get_engine so an engine can report a run-wide change as a run warning.
    warn: Callable[[str], None] | None = None

    def __init__(
        self,
        environment: EnvironmentDescription,
        model: str,
        provider_name: str,
        requester: StructuredRequester,
        text_requester: TextRequester | None = None,
    ) -> None:
        self.environment = environment
        self.model = model
        self.provider_name = provider_name
        self._request = requester
        self._request_text = text_requester
        # One record per request sent, for the bundle's raw_responses. Adapters whose reply
        # names a model set ``reported_model`` while the request runs; one that sends again
        # inside a request after a refusal counts each refused send in ``resends``.
        self.calls: list[dict[str, str | None]] = []
        self.reported_model: str | None = None
        self.resends = 0
        # The latest reply as the provider sent it, for callers that keep the raw text.
        self.last_reply: str | None = None

    def request_text(self, system: str, user: str, *, stage: str = "text") -> str:
        """Request an unconstrained artifact while retaining provider error mapping."""
        if self._request_text is None:
            raise RuntimeError(f"{self.provider_name} does not provide text artifact requests")
        return self._call_provider(self._request_text, stage, system, user)

    def generate_clauses(
        self,
        task: str,
        history: str = "",
    ) -> tuple[GeneratorClause, ...]:
        """Request and validate the Generator's constrained answer, one entry per task clause."""
        schema = clauses_schema(task, self.environment)
        response_text = self._request_structured(
            read_prompt("compiler", "generator"),
            render_prompt(
                "compiler",
                "generator",
                environment_markdown=self.environment.markdown,
                task=task,
                history=history,
            ),
            schema,
            "declare_proposal",
        )
        return parse_clauses(response_text, self.environment, self.provider_name)

    def describe_states(
        self,
        task: str,
        clauses_json: str,
        candidate_rm: str,
        roles: Mapping[str, str],
        **critic_info: str,
    ) -> tuple[str, ...]:
        """Request one validated description per node, in the order of ``roles``.

        ``roles`` maps each node identifier to its role (``final``, ``rejecting`` or
        ``in progress``); the prompt shows both and the reply is keyed by node. ``critic_info``,
        when given, holds the critic's ``clues`` and ``warnings`` prompt fields: the user prompt
        then ends with them and the critic's clause guide (``Configuration.tagger_critic_info``).
        """
        user = render_prompt(
            "compiler",
            "rm_tagger",
            environment_markdown=self.environment.markdown,
            task=task,
            clauses_json=clauses_json,
            reward_machine=candidate_rm,
            nodes_json=json.dumps(dict(roles)),
        )
        if critic_info:
            user += "\n\n" + render_prompt("compiler", "rm_tagger_critic_info", **critic_info)
        response_text = self._request_structured(
            read_prompt("compiler", "rm_tagger"),
            user,
            state_descriptions_schema(tuple(roles)),
            "rm_tagger",
        )
        return parse_state_descriptions(response_text, tuple(roles))

    def review_candidate(
        self,
        task: str,
        clauses_json: str,
        candidate_rm: str,
        warnings: Sequence[str],
        clues: str = "",
    ) -> CriticResult:
        """Review one compiled candidate: its clauses against the task, and the machine.

        ``clues`` is the compiler's clue block for the candidate; the prompt shows ``None.``
        under its heading when it is empty.
        """
        response = self._request_structured(
            read_prompt("compiler", "critic"),
            render_prompt(
                "compiler",
                "critic",
                environment_markdown=self.environment.markdown,
                task=task,
                clauses_json=clauses_json,
                reward_machine=machine_view(candidate_rm),
                clues=clues,
                warnings="\n".join(f"- {warning}" for warning in warnings),
            ),
            critic_schema(),
            "critic",
        )
        return parse_critic(response)

    def review_labeling(
        self,
        task: str,
        candidate_rm: str,
        api: str,
        labeling: str,
        **context: str,
    ) -> CriticResult:
        """Review generated labeling predicates with the compiler's grounded context.

        ``context`` carries the prompt fields ``clauses_json``, ``state_descriptions_json``,
        ``nodes_json`` and ``propositions_json``; the prompt renderer rejects a missing one.
        """
        response = self._request_structured(
            read_prompt("compiler", "labeling_reviewer"),
            render_prompt(
                "compiler",
                "labeling_reviewer",
                environment_markdown=self.environment.markdown,
                task=task,
                reward_machine=machine_view(candidate_rm),
                api=api,
                labeling=labeling,
                **context,
            ),
            critic_schema(),
            "labeling_critic",
        )
        return parse_critic(response)

    def _request_structured(
        self,
        system: str,
        user: str,
        schema: dict,
        name: str,
    ) -> str:
        return self._call_provider(self._request, name, system, user, schema, name)

    def _call_provider(
        self, request: Callable[..., str], stage: str, *arguments: str | dict
    ) -> str:
        """Call the provider and map its errors, repeating a transient HTTP 400 first.

        OpenCode answers some valid requests with a random HTTP 400 that sticks to the
        session: the same call succeeds on a new session. Each repeat starts a new session
        first. The repeats happen here, so they never use up a refinement attempt; a 400
        that survives every repeat is retryable like the other transient provider errors.
        Every request sent, repeats and failures included, adds a record to ``calls``.
        """
        repeats = 0
        while True:
            self.reported_model = None
            self.resends = 0
            try:
                self.last_reply = request(self.model, *arguments)
                return self.last_reply
            except BadRequestError as error:
                # A request over the context window fails the same on every session, at any stage.
                if _is_context_overflow(error):
                    action = "review" if stage.endswith("critic") else "generate"
                    raise ContextExceededError(
                        f"{stage.replace('_', '-')}-{CONTEXT_EXCEEDED}: the machine is too complex "
                        f"to {action}, its {stage} request is larger than the model's context window"
                    ) from error
                repeats += 1
                if repeats > Configuration.PROVIDER_RETRIES:
                    raise RetryableEngineError(str(error)) from error
                self._check_stopped()
                self._renew_session()
                sleep(Configuration.PROVIDER_RETRY_WAIT_S)
            except Exception as error:
                raise classify_provider_error(error) from error
            finally:
                sent = {
                    "stage": stage,
                    # Every critic request is named ``critic`` or ``<something>_critic``.
                    "role": "critic" if stage.endswith("critic") else "generator",
                    "model_requested": self.model,
                }
                # A refused send got no reply, so it names no model; the last record is the reply's.
                for _ in range(self.resends):
                    self.calls.append({**sent, "model_reported": None})
                self.calls.append({**sent, "model_reported": self.reported_model})

    def _check_stopped(self) -> None:
        """Abort the retry loop instead of retrying again once the run was stopped."""
        if self.should_stop is not None and self.should_stop():
            raise RunCancelled("Stopped by the user")

    def _renew_session(self) -> None:
        """Start a new provider session; a provider whose errors stick to one overrides this."""
