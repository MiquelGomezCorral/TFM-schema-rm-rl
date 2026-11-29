import json
import os
import subprocess
import sys
import unittest
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from nl2ltl.declare.declare import Existence
from openai.types.chat import ChatCompletionChunk
from pylogics.syntax.ltl import Atomic

from scripts.generate_larm import generate_compiler
from scripts.generate_rm import EMBEDDING_INSTRUCTION, generate_rm, tag_states
from src.compiler import (
    CompilationResult,
    RewardSwitches,
    TaskClauses,
    compiler_machine_to_paper,
    serialize_paper_reward_machine,
)
from src.compiler.reward_machine import RewardMachineStructure, Transition
from src.config import Configuration, PriorityLevel
from src.engines import (
    CriticResult,
    CriticValidationError,
    ImmediateEngineError,
    OpenCodeEngine,
    ProposalValidationError,
    RetryableEngineError,
)
from src.engines.structured import GeneratorClause, parse_critic
from src.models import EnvironmentDescription, EnvironmentValidationError
from src.utils import (
    GenerationHooks,
    PipelineStep,
    Progress,
    StepState,
    load_step_trace,
    setup_environment_and_engines,
)
from src.utils.generation_pipeline import derive_output_paths

FACTS = "# Demo\n## Propositions\n- `done`: Finished\n"
CODE = "# Demo: code notes\n\n## Labeling API\n\n- `env.grid.get(x, y)`: the object at a cell\n"
# What the clause generator and the critic load, and what the labeling steps load.
ENV = EnvironmentDescription.from_markdown(FACTS, source="demo.md")
LABELING_ENV = EnvironmentDescription.from_markdown(f"{FACTS}\n\n{CODE}", source="demo.md")
SELECTION = GeneratorClause(
    "finish done",
    "Existence",
    ("done",),
    PriorityLevel.HARD,
    Existence(Atomic("done")),
)


def prop(task="finish"):
    return TaskClauses(task=task, clauses=())


def result(text="serialized-rm"):
    return CompilationResult(
        ENV,
        prop(),
        RewardMachineStructure((0, 1), 0, 1, (), (Transition(0, 1, ("done",), 0.0),)),
        text,
    )


def streamed_reply(content):
    """One OpenCode reply as the streamed chunks the engine reads; ``[]`` is an empty stream."""
    chunk = {
        "id": "reply",
        "object": "chat.completion.chunk",
        "created": 0,
        "model": "model",
        "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": "stop"}],
    }
    return [ChatCompletionChunk.model_validate(chunk)]


class EmbeddingResponse:
    """Minimal context manager standing in for one live HTTP embedding response."""

    def __init__(self, body):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


class Engine:
    def __init__(self):
        self.environment = ENV
        self.candidates = []
        self.warnings = []
        self.histories = []
        self.generator_replies = []
        self.tag_nodes = []
        self.tag_results = []
        self.labeling_requests = []
        self.labeling_reviews = []
        self.labeling_results = []
        self.labeling_verdicts = []

    def generate_clauses(self, task, history=""):
        self.histories.append(history)
        value = self.generator_replies.pop(0) if self.generator_replies else (SELECTION,)
        if isinstance(value, BaseException):
            raise value
        return value

    def describe_states(self, task, clauses, candidate, roles, **critic_info):
        nodes = tuple(roles)
        self.tag_nodes.append(nodes)
        value = self.tag_results.pop(0) if self.tag_results else None
        if isinstance(value, BaseException):
            raise value
        if value is None:
            return tuple(f"description {node}" for node in nodes)
        return value

    def review_candidate(self, task, clauses_json, candidate, warnings=(), clues=""):
        self.candidates.append(candidate)
        self.warnings.append(tuple(warnings))
        value = self.verdicts.pop(0)
        if isinstance(value, BaseException):
            raise value
        return value

    def request_text(self, system, user, stage="text"):
        self.labeling_requests.append(user)
        value = (
            self.labeling_results.pop(0)
            if self.labeling_results
            else ("```python\ndef done(env):\n    return True\n```")
        )
        if isinstance(value, BaseException):
            raise value
        return value

    def review_labeling(self, **values):
        self.labeling_reviews.append(values)
        value = (
            self.labeling_verdicts.pop(0)
            if self.labeling_verdicts
            else CriticResult(True, "NO CHANGES NEEDED")
        )
        if isinstance(value, BaseException):
            raise value
        return value


class OrchestrationTests(unittest.TestCase):
    def setUp(self):
        self.log_directory = TemporaryDirectory()
        self.addCleanup(self.log_directory.cleanup)
        self.logs_patch = patch.object(Configuration, "LOGS_PATH", Path(self.log_directory.name))
        self.addCleanup(self.logs_patch.stop)
        self.logs_patch.start()
        # "demo.md" does not exist on disk: only code=True returns the text with the API.
        from_file_patch = patch.object(
            EnvironmentDescription,
            "from_file",
            side_effect=lambda _path, *, code=False: LABELING_ENV if code else ENV,
        )
        self.addCleanup(from_file_patch.stop)
        from_file_patch.start()
        self.engine = Engine()
        self.engine.verdicts = []
        self.critic = Engine()
        self.critic.verdicts = []
        self.saved = Mock()

    def execute(self, tasks=("finish",), *, hooks=None, compiled=None, run_stats=None, **flags):
        CONFIG = Configuration(environment="demo.md", tasks=list(tasks), output="out.rm", **flags)
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths",
                return_value=tuple(Path(f"out-{i}.rm") for i in range(len(tasks))),
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch(
                "scripts.generate_rm.build_compilation_result",
                return_value=compiled or result(),
            ),
        ):
            return generate_rm(CONFIG, hooks, run_stats=run_stats)

    def test_first_attempt_acceptance(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.assertTrue(self.execute())
        self.saved.assert_called_once()

    def test_generator_that_never_answers_draws_no_candidate(self):
        self.engine.generator_replies = [RetryableEngineError("generator unavailable")] * 20
        run_stats = []
        CONFIG = Configuration(environment="demo.md", tasks=["finish"], output="out.rm")
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
        ):
            self.assertFalse(generate_rm(CONFIG, run_stats=run_stats, write_outputs=False))
        self.assertEqual(len(self.engine.histories), Configuration.OUTAGE_RETRIES + 1)
        self.assertEqual(run_stats[0]["attempts"], 0)

    def test_failed_critic_request_is_retried_on_the_same_candidate(self):
        self.critic.verdicts = [
            RetryableEngineError("critic unavailable"),
            CriticValidationError("malformed critic output"),
            CriticResult(True, "ok"),
        ]
        warnings = []

        self.assertTrue(self.execute(hooks=GenerationHooks(warning=warnings.append)))

        self.assertEqual(self.engine.histories, ["None."])  # one candidate was generated
        self.assertEqual(len(self.critic.candidates), 3)
        self.assertEqual(len(warnings), 2)

    def test_critic_that_keeps_failing_ends_the_run_without_a_new_candidate(self):
        self.critic.verdicts = [RetryableEngineError("Connection error.")] * (
            Configuration.OUTAGE_RETRIES + 1
        )
        failures, run_stats = [], []

        self.assertFalse(
            self.execute(hooks=GenerationHooks(failure=failures.append), run_stats=run_stats)
        )

        self.assertEqual(self.engine.histories, ["None."])
        self.assertEqual(len(self.critic.candidates), Configuration.OUTAGE_RETRIES + 1)
        self.assertEqual(run_stats[0]["attempts"], 1)  # the candidate keeps its attempt
        self.assertIn("Critic failed", failures[0])
        self.assertIn("Connection error.", failures[0])

    def test_critic_rejection_recompiles_and_keeps_history(self):
        self.critic.verdicts = [
            CriticResult(False, "fix rm"),
            CriticResult(True, "ok"),
        ]
        compiled = [result("rm-1"), result()]
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", side_effect=compiled),
        ):
            self.assertTrue(
                generate_rm(Configuration(environment="demo.md", tasks=["finish"], output="out.rm"))
            )
        self.assertIn("rm-1", self.engine.histories[1])
        self.assertIn("fix rm", self.engine.histories[1])
        self.assertIn('"source": "critic"', self.engine.histories[1])

    def test_candidates_use_attempts_and_provider_outages_do_not(self):
        self.engine.generator_replies = [
            RetryableEngineError("provider down"),
            RetryableEngineError("timeout"),
            ProposalValidationError("malformed"),
        ]
        self.critic.verdicts = [CriticResult(False, "fix rm"), CriticResult(True, "ok")]
        messages, warnings = [], []

        accepted = self.execute(
            hooks=GenerationHooks(progress=messages.append, warning=warnings.append)
        )

        self.assertTrue(accepted)
        # The malformed answer and the critic rejection each use an attempt; the two
        # provider outages before them use none.
        self.assertTrue(any("attempt 3/3 accepted" in message for message in messages))
        self.assertEqual(len(warnings), 3)
        self.assertIn("provider failed: provider down, attempt 1/3 kept", warnings[0])
        self.assertIn("proposal invalid: malformed, attempt 1/3 used", warnings[2])
        history = json.loads(self.engine.histories[-1])
        self.assertEqual([item["source"] for item in history], ["generator", "critic"])

    def test_empty_provider_answer_is_a_content_failure_with_history(self):
        clauses_reply = (
            '{"clauses":[{"normalized_clause":"finish done","pattern":"Existence",'
            '"propositions":["done"],"priority":"hard"}]}'
        )

        self.critic.verdicts = [CriticResult(True, "ok")]
        warnings = []
        with (
            patch.dict(os.environ, {"OPENCODE_API_KEY": "key"}),
            patch("src.engines.provider_engines.OpenAI") as openai,
        ):
            create = openai.return_value.chat.completions.create
            create.side_effect = [
                [],
                streamed_reply(clauses_reply),
                streamed_reply('{"u0": "start", "u1": "done"}'),
            ]
            self.engine = OpenCodeEngine(ENV, "model")
            self.assertTrue(self.execute(hooks=GenerationHooks(warning=warnings.append)))

        self.assertEqual(len(warnings), 1)
        self.assertIn("proposal invalid: OpenCode returned no structured proposal", warnings[0])
        retry_prompt = create.call_args_list[1].kwargs["messages"][1]["content"]
        self.assertIn("OpenCode returned no structured proposal", retry_prompt)

    def test_empty_tagging_answer_stays_inside_the_tagging_loop(self):
        clauses_reply = (
            '{"clauses":[{"normalized_clause":"finish done","pattern":"Existence",'
            '"propositions":["done"],"priority":"hard"}]}'
        )
        empty = []
        for tagging, accepted in (
            ([empty, streamed_reply('{"u0": "start", "u1": "done"}')], True),
            ([empty, empty, empty], False),
        ):
            self.critic = Engine()
            self.critic.verdicts = [CriticResult(True, "ok")]
            warnings, failures = [], []
            hooks = GenerationHooks(warning=warnings.append, failure=failures.append)
            with (
                patch.dict(os.environ, {"OPENCODE_API_KEY": "key"}),
                patch("src.engines.provider_engines.OpenAI") as openai,
            ):
                create = openai.return_value.chat.completions.create
                create.side_effect = [streamed_reply(clauses_reply), *tagging]
                self.engine = OpenCodeEngine(ENV, "model")
                self.assertEqual(self.execute(hooks=hooks), accepted)

            # One generation and one critic review, however the tagging requests end.
            self.assertEqual(create.call_count, 1 + len(tagging))
            self.assertEqual(len(self.critic.candidates), 1)
            self.assertEqual(len(warnings), len(tagging) - (1 if accepted else 0))
            self.assertIn("state tagging request 1/3 failed", warnings[0])
            if not accepted:
                self.assertIn("State-description tagging failed after 3 requests", failures[0])

    def test_state_tagging_retry_warns(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.engine.tag_results = [RetryableEngineError("bad json")]
        warnings = []

        self.assertTrue(self.execute(hooks=GenerationHooks(warning=warnings.append)))

        self.assertEqual(len(warnings), 1)
        self.assertIn("state tagging request 1/3 failed: bad json", warnings[0])

    def test_exhaustion_and_later_task_failure_write_nothing(self):
        self.critic.verdicts = [CriticResult(False, "no")] * 3
        self.assertFalse(self.execute())
        self.saved.assert_not_called()
        self.critic.verdicts = [CriticResult(True, "ok")] + [CriticResult(False, "no")] * 3
        self.assertFalse(self.execute(("one", "two")))
        self.saved.assert_not_called()

    def test_compile_warnings_reach_the_progress_log_and_the_critic(self):
        warning = "Rule-only task: no hard goal clause"
        messages = []
        self.critic.verdicts = [CriticResult(True, "ok")]
        compiled = replace(result(), warnings=(warning,))
        self.assertTrue(
            self.execute(hooks=GenerationHooks(progress=messages.append), compiled=compiled)
        )
        self.assertTrue(any(f"warning — {warning}" in message for message in messages))
        self.assertEqual(self.critic.warnings, [(warning,)])

    def test_critic_toggle(self):
        self.assertTrue(self.execute(critic=False))
        self.assertFalse(self.critic.candidates)
        self.assertTrue(self.engine.tag_nodes)

    def test_multiple_task_output_names_are_numbered(self):
        CONFIG = Configuration(environment="demo.md", tasks=["one", "two"], output="batch.rm")
        self.assertEqual(
            [path.name for path in derive_output_paths(CONFIG)],
            ["batch-1.rm", "batch-2.rm"],
        )

    def test_blank_task_fails_before_setup_or_generation(self):
        CONFIG = Configuration(environment="demo.md", tasks=["  "], output="out.rm")
        with (
            patch("scripts.generate_rm.setup_environment_and_engines") as setup,
            patch("scripts.generate_rm._Pipeline._generate_clauses") as propose,
            self.assertRaises(ValueError),
        ):
            generate_rm(CONFIG)
        setup.assert_not_called()
        propose.assert_not_called()

    def test_retryable_immediate_and_mona_failures(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.engine.generator_replies = [RetryableEngineError("rate"), (SELECTION,)]
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
        ):
            self.assertTrue(
                generate_rm(
                    Configuration(
                        environment="demo.md",
                        tasks=["finish"],
                        output="out.rm",
                    )
                )
            )
        with patch(
            "scripts.generate_rm.setup_environment_and_engines",
            side_effect=ImmediateEngineError("denied"),
        ):
            self.assertFalse(
                generate_rm(Configuration(environment="demo.md", tasks=["finish"], output="out.rm"))
            )
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch(
                "scripts.generate_rm.translate_formulas", side_effect=RuntimeError("MONA failed")
            ),
        ):
            self.assertFalse(
                generate_rm(Configuration(environment="demo.md", tasks=["finish"], output="out.rm"))
            )

    def test_compiler_failure_is_recorded_as_compiler_source(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch(
                "scripts.generate_rm.translate_formulas",
                side_effect=[ValueError("bad candidate"), ()],
            ),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
        ):
            self.assertTrue(
                generate_rm(
                    Configuration(
                        environment="demo.md",
                        tasks=["finish"],
                        output="out.rm",
                    )
                )
            )
        self.assertIn('"source": "compiler"', self.engine.histories[1])

    def test_malformed_clauses_are_recorded_as_generator_source(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.engine.generator_replies = [ProposalValidationError("malformed"), (SELECTION,)]
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
        ):
            self.assertTrue(
                generate_rm(
                    Configuration(
                        environment="demo.md",
                        tasks=["finish"],
                        output="out.rm",
                    )
                )
            )
        self.assertIn('"source": "generator"', self.engine.histories[1])

    def test_strict_critic_and_cli_flags(self):
        self.assertEqual(
            parse_critic('{"accepted":true,"feedback":"ok"}'), CriticResult(True, "ok")
        )
        for value in (
            "{}",
            '{"accepted":true,"feedback":""}',
            '{"accepted":"yes","feedback":"ok"}',
        ):
            with self.assertRaises(ValueError):
                parse_critic(value)
        env = os.environ | {"PYTHONPATH": "app"}
        command = [sys.executable, "app/main.py", "generate-rm", "--help"]
        help_text = subprocess.run(
            command, capture_output=True, text=True, env=env, check=True
        ).stdout
        self.assertIn("--no-critic", help_text)

    def test_critic_reviews_the_compiled_machine_before_tagging(self):
        order = []
        engine = SimpleNamespace(
            environment=ENV,
            generate_clauses=lambda task, history="": order.append("generator") or (SELECTION,),
            describe_states=lambda *args, **kwargs: order.append("tagger") or ("first", "second"),
            review_candidate=lambda task, clauses, candidate, warnings=(), clues="": (
                order.append("critic") or CriticResult(True, "ok")
            ),
        )
        CONFIG = Configuration(environment="demo.md", tasks=["finish"], output="out.rm")
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, engine, engine),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results"),
            patch(
                "scripts.generate_rm.map_to_ltlf",
                side_effect=lambda *args: order.append("LTLf") or prop(),
            ),
            patch(
                "scripts.generate_rm.translate_formulas",
                side_effect=lambda *args, **kwargs: order.append("DFA") or (),
            ),
            patch(
                "scripts.generate_rm.build_compilation_result",
                side_effect=lambda *args, **kwargs: order.append("RM") or result(),
            ),
        ):
            self.assertTrue(generate_rm(CONFIG))
        self.assertEqual(
            order,
            ["generator", "LTLf", "DFA", "RM", "critic", "tagger"],
        )

    def test_tagging_retries_exhaust_without_restarting_generation(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.engine.tag_results = [RetryableEngineError("malformed descriptions")] * 3
        failures = []
        events = []
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
        ):
            status = generate_rm(
                Configuration(environment="demo.md", tasks=["finish"], output="out.rm"),
                hooks=GenerationHooks(failure=failures.append, event=events.append),
            )
        self.assertFalse(status)
        self.assertEqual(len(self.engine.histories), 1)
        self.assertEqual(len(self.engine.tag_nodes), 3)
        self.assertEqual(len(self.critic.candidates), 1)
        self.saved.assert_not_called()
        self.assertIn("State-description tagging failed", failures[-1])
        self.assertIn("malformed descriptions", failures[-1])
        failed = [event for event in events if event.state is StepState.FAILED]
        self.assertEqual(failed[-1].step, PipelineStep.STATE_DESCRIPTIONS)
        self.assertIn("State-description tagging failed", failed[-1].detail)

    def test_labeling_runs_after_rm_acceptance_with_role_engines(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        CONFIG = Configuration(
            environment="demo.md", tasks=["finish"], output="out.rm", labeling=True
        )
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
            patch("src.utils.generation_pipeline._preflight_labeling_bundles"),
            patch(
                "src.utils.generation_pipeline._write_labeling_bundles",
                return_value=(Path("out-bundle"),),
            ),
        ):
            self.assertTrue(generate_rm(CONFIG))
        self.assertEqual(len(self.engine.labeling_requests), 1)
        self.assertEqual(self.engine.labeling_reviews, [])
        self.assertEqual(self.critic.labeling_requests, [])
        self.assertEqual(len(self.critic.labeling_reviews), 1)
        review = self.critic.labeling_reviews[0]
        # The labeling generator and its critic read the code file; the saved result keeps it.
        self.assertIn("env.grid.get", self.engine.labeling_requests[0])
        self.assertEqual(review["api"], "- `env.grid.get(x, y)`: the object at a cell")
        self.assertIs(self.saved.call_args.args[0][0].environment, LABELING_ENV)
        self.assertIn("def done(env)", review["labeling"])
        self.assertIn('"u0": "description u0"', review["state_descriptions_json"])
        self.assertIn('"done"', review["propositions_json"])

    def test_state_descriptions_disabled_skips_stage_and_provider(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        events = []
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
        ):
            self.assertTrue(
                generate_rm(
                    Configuration(
                        environment="demo.md",
                        tasks=["finish"],
                        output="out.rm",
                        state_descriptions=False,
                    ),
                    hooks=GenerationHooks(event=events.append),
                )
            )
        descriptions = [event for event in events if event.step is PipelineStep.STATE_DESCRIPTIONS]
        self.assertTrue(descriptions)
        self.assertTrue(all(event.state is StepState.SKIPPED for event in descriptions))
        self.assertEqual(self.engine.tag_nodes, [])

    def test_state_descriptions_are_required_by_labeling_and_embeddings(self):
        with self.assertRaisesRegex(ValueError, "state descriptions"):
            Configuration(
                environment="demo.md",
                tasks=["t"],
                output="o.rm",
                state_descriptions=False,
                embeddings=True,
            )

    def test_labeling_disabled_skips_stage_and_provider(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        events = []
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
        ):
            self.assertTrue(
                generate_rm(
                    Configuration(environment="demo.md", tasks=["finish"], output="out.rm"),
                    hooks=GenerationHooks(event=events.append),
                )
            )
        labeling = [event for event in events if event.step is PipelineStep.LABELING]
        self.assertTrue(labeling)
        self.assertTrue(all(event.state is StepState.SKIPPED for event in labeling))
        embeddings = [event for event in events if event.step is PipelineStep.EMBEDDINGS]
        self.assertTrue(embeddings)
        self.assertTrue(all(event.state is StepState.SKIPPED for event in embeddings))
        self.assertEqual(self.engine.labeling_requests, [])
        self.assertEqual(self.critic.labeling_reviews, [])

    def test_labeling_retries_exhaust_without_restarting_generation(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.engine.labeling_results = [RuntimeError("provider down")] * 3
        failures = []
        events = []
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
            patch("src.utils.generation_pipeline._preflight_labeling_bundles"),
            patch("src.utils.generation_pipeline._write_labeling_bundles"),
        ):
            status = generate_rm(
                Configuration(
                    environment="demo.md",
                    tasks=["finish"],
                    output="out.rm",
                    labeling=True,
                ),
                hooks=GenerationHooks(failure=failures.append, event=events.append),
            )
        self.assertFalse(status)
        self.assertEqual(len(self.engine.labeling_requests), 3)
        self.assertEqual(len(self.critic.candidates), 1)
        self.assertEqual(len(self.engine.histories), 1)
        self.assertIn("Labeling generation failed after 3 requests", failures[-1])
        failed = [event for event in events if event.state is StepState.FAILED]
        self.assertEqual(failed[-1].step, PipelineStep.LABELING)

    def test_description_failure_saves_the_accepted_machine(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.engine.tag_results = [RetryableEngineError("malformed descriptions")] * 3
        with TemporaryDirectory() as directory:
            CONFIG = Configuration(
                environment="demo.md",
                tasks=["finish"],
                output="out.rm",
                mode="compiler",
                bundle=Path(directory) / "failed",
            )
            with (
                patch(
                    "scripts.generate_rm.setup_environment_and_engines",
                    return_value=(ENV, self.engine, self.critic),
                ),
                patch(
                    "src.utils.generation_pipeline.derive_output_paths",
                    return_value=(Path("out.rm"),),
                ),
                patch("scripts.generate_rm.translate_formulas", return_value=()),
                patch("scripts.generate_rm.build_compilation_result", return_value=result()),
                self.assertRaisesRegex(RuntimeError, "descriptions stage"),
            ):
                generate_compiler(CONFIG, LABELING_ENV)
            manifest = json.loads((CONFIG.bundle / "manifest.json").read_text(encoding="utf-8"))
            self.assertIn("(u0, done) -> u1", (CONFIG.bundle / "reward_machine.txt").read_text())
            self.assertEqual(
                manifest["stage_status"],
                {"reward_machine": "complete", "descriptions": "failed", "labeling": "pending"},
            )
            self.assertEqual(manifest["inputs"]["environment_markdown"], LABELING_ENV.markdown)

    def test_labeling_bundles_are_written_and_preflighted(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            output_path = root / "RMs" / "out.rm"
            CONFIG = Configuration(
                environment="demo.md",
                tasks=["finish"],
                output="out.rm",
                labeling=True,
                generator_model="generator-model",
                critic_model="critic-model",
                reward_well=False,
            )
            CONFIG.OUTPUT_PATH = root
            build = Mock(return_value=result())
            patches = (
                patch(
                    "scripts.generate_rm.setup_environment_and_engines",
                    return_value=(ENV, self.engine, self.critic),
                ),
                patch(
                    "src.utils.generation_pipeline.derive_output_paths", return_value=(output_path,)
                ),
                patch("src.utils.generation_pipeline.save_results", self.saved),
                patch("scripts.generate_rm.translate_formulas", return_value=()),
                patch("scripts.generate_rm.build_compilation_result", build),
            )
            completion = []
            with patches[0], patches[1], patches[2], patches[3], patches[4]:
                self.assertTrue(
                    generate_rm(
                        CONFIG,
                        hooks=GenerationHooks(
                            completion=lambda results, paths: completion.append(results)
                        ),
                    )
                )
            bundle_path = root / "bundles" / "out"
            self.assertTrue((bundle_path / "labeling.py").exists())
            self.assertEqual(completion[-1][0].bundle_path, bundle_path)
            self.saved.assert_called_once()
            manifest = json.loads((bundle_path / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["validation"], {"structural": True, "critic": True})
            self.assertEqual(manifest["provenance"]["stamp"]["attempts"], 1)
            self.assertEqual(manifest["stage_status"]["labeling"], "complete")
            self.assertEqual(manifest["stage_status"]["descriptions"], "complete")
            self.assertIn("env.grid.get", manifest["api_definitions"]["labeling"])
            # The judge reviews code, so the manifest stores the text the labeling step read.
            self.assertEqual(manifest["inputs"]["environment_markdown"], LABELING_ENV.markdown)
            self.assertEqual(
                manifest["api_definitions"]["labeling"],
                manifest["generation"]["labeling_api"],
            )
            self.assertEqual(manifest["generation"]["attempt_classification"], "first_attempt")
            attempts = json.loads((bundle_path / "attempts.json").read_text(encoding="utf-8"))
            self.assertEqual([item["stage"] for item in attempts], ["compiler", "labeling"])
            self.assertEqual(
                manifest["effective_settings"],
                {
                    "mode": "compiler",
                    "generator_model": "generator-model",
                    "critic_model": "critic-model",
                    "max_attempts": 3,
                    "reward_progress": True,
                    "reward_well": False,
                    "reward_soft_break": True,
                    "reward_soft_pending": True,
                    "reward_end_judgment": False,
                    "reward_promise_cost": False,
                    "recurrent_soft_penalty": True,
                    "fold_soft_absence": True,
                    "minimize_machine": True,
                    "soft_break_cost": 1.0,
                    "soft_breaks_per_step": 1,
                    "hard_ceiling": True,
                    "gamma": 0.99,
                    "step_limit": None,
                },
            )
            self.assertEqual(build.call_args.args[3], RewardSwitches.from_config(CONFIG))
            self.critic.verdicts = [CriticResult(True, "ok")]
            self.saved.reset_mock()
            with (
                patches[0],
                patches[1],
                patches[2],
                patches[3],
                patches[4],
                self.assertRaisesRegex(ValueError, "already exist"),
            ):
                generate_rm(CONFIG)
            self.saved.assert_not_called()

    def test_machine_over_the_prompt_bound_is_tagged_from_the_state_list_in_batches(self):
        states = tuple(range(45))
        transitions = tuple(Transition(state, state + 1, ("done",), 0.0) for state in states[:-1])
        structure = RewardMachineStructure(states, 0, 44, (), transitions)
        text = serialize_paper_reward_machine(
            compiler_machine_to_paper(structure, ENV.proposition_ids)
        )
        compiled = CompilationResult(ENV, prop(), structure, text)
        engine = Mock()
        engine.describe_states.side_effect = lambda task, clauses, machine, roles: tuple(
            f"description {node}" for node in roles
        )

        with patch.object(Configuration, "MACHINE_PROMPT_MAX_CHARS", len(text) - 1):
            tag_states(engine, "finish", compiled, Mock())

        requests = [call.args for call in engine.describe_states.call_args_list]
        self.assertEqual([len(roles) for *_, roles in requests], [20, 20, 5])
        for _, _, machine, roles in requests:
            lines = machine.split("STATE_LIST:\n")[1].splitlines()
            self.assertEqual([line.split(":")[0] for line in lines], list(roles))
            self.assertNotIn("(u0, done)", machine)
        self.assertIn("u0: start", requests[0][2])
        self.assertIn("u44: final: every hard goal is reached", requests[2][2])
        # Each batch names every state's role beside it.
        self.assertEqual((requests[0][3]["u0"], requests[2][3]["u44"]), ("in progress", "final"))

    def test_embeddings_stage_is_single_text_cached_and_persisted(self):
        requests = []

        def fake_urlopen(request, timeout=None):
            requests.append(json.loads(request.data.decode()))
            body = json.dumps(
                {
                    "data": [{"index": 0, "embedding": [5.0, 0.0]}],
                    "model": "nomic-embed-text",
                }
            ).encode()
            return EmbeddingResponse(body)

        with TemporaryDirectory() as directory:
            root = Path(directory)
            output_path = root / "RMs" / "out.rm"
            completion = []

            def config(**overrides):
                value = Configuration(
                    environment="demo.md",
                    tasks=["finish"],
                    output="out.rm",
                    embeddings=True,
                    **overrides,
                )
                value.OUTPUT_PATH = root
                value.EMBEDDINGS_PATH = root / "embeddings"
                return value

            def run(value):
                self.critic.verdicts = [CriticResult(True, "ok")]
                patches = (
                    patch(
                        "scripts.generate_rm.setup_environment_and_engines",
                        return_value=(ENV, self.engine, self.critic),
                    ),
                    patch(
                        "src.utils.generation_pipeline.derive_output_paths",
                        return_value=(output_path,),
                    ),
                    patch("src.utils.generation_pipeline.save_results", self.saved),
                    patch("scripts.generate_rm.translate_formulas", return_value=()),
                    patch("scripts.generate_rm.build_compilation_result", return_value=result()),
                )
                with ExitStack() as stack:
                    stack.enter_context(
                        patch("src.arm_fm.evaluation.urlopen", side_effect=fake_urlopen)
                    )
                    for item in patches:
                        stack.enter_context(item)
                    return generate_rm(
                        value,
                        hooks=GenerationHooks(
                            completion=lambda results, paths: completion.append(results)
                        ),
                    )

            self.assertTrue(run(config()))
            artifact = json.loads(
                (root / "embeddings" / "out" / "embeddings.json").read_text(encoding="utf-8")
            )
            self.assertEqual(len(requests), 2)
            self.assertEqual(
                {item["input"] for item in requests},
                {"description u0", "description u1"},
            )
            self.assertEqual(artifact["nodes"], ["u0", "u1"])
            self.assertEqual(
                artifact["effective_texts"],
                {"u0": "description u0", "u1": "description u1"},
            )
            self.assertEqual(artifact["settings"]["extraction"], "server-mean-pooling-last-layer")
            self.assertEqual(artifact["settings"]["model_revision"], config().embedding_revision)
            self.assertEqual(artifact["settings"]["dimension"], 2)
            self.assertEqual(completion[-1][0].embeddings["u0"], [1.0, 0.0])
            self.assertEqual(
                completion[-1][0].embedding_path,
                root / "embeddings" / "out" / "embeddings.json",
            )
            self.assertTrue((root / "embeddings" / "cache.json").exists())
            self.saved.reset_mock()
            with self.assertRaisesRegex(ValueError, "already exist"):
                run(config())
            self.saved.assert_not_called()
            requests.clear()
            self.assertTrue(run(config(overwrite=True)))
            self.assertEqual(requests, [])
            requests.clear()
            self.assertTrue(run(config(overwrite=True, embedding_context=True)))
            inputs = sorted(item["input"] for item in requests)
            self.assertEqual(len(inputs), 2)
            for node, text in zip(("u0", "u1"), inputs, strict=True):
                self.assertTrue(text.startswith(EMBEDDING_INSTRUCTION))
                self.assertIn("### Reward Machine\n", text)
                self.assertTrue(text.endswith(f"### State\ndescription {node}"))
            contextual = json.loads(
                (root / "embeddings" / "out" / "embeddings.json").read_text(encoding="utf-8")
            )
            context = contextual["settings"]["context"]
            self.assertEqual(contextual["effective_texts"]["u0"], f"{context}\ndescription u0")
            # Labeling puts the code file into the result; the embedding context stays facts-only.
            self.assertTrue(run(config(overwrite=True, embedding_context=True, labeling=True)))
            self.assertIn("env.grid.get", self.engine.labeling_requests[-1])
            labeled = json.loads(
                (root / "embeddings" / "out" / "embeddings.json").read_text(encoding="utf-8")
            )
            self.assertEqual(labeled["settings"]["context"], context)
            self.assertNotIn("Labeling API", labeled["settings"]["context"])

    def test_labeling_needs_the_environment_api_section(self):
        undeclared = EnvironmentDescription.from_markdown(
            "# Demo\n## Propositions\n- `done`: Finished", source="demo.md"
        )

        self.assertEqual(
            LABELING_ENV.require_labeling_api(), "- `env.grid.get(x, y)`: the object at a cell"
        )
        with self.assertRaisesRegex(EnvironmentValidationError, "## Labeling API"):
            undeclared.require_labeling_api()

    def test_rejected_candidate_is_never_tagged(self):
        self.critic.verdicts = [
            CriticResult(False, "fix rm"),
            CriticResult(True, "ok"),
        ]
        self.engine.tag_results = [("b0", "b1")]
        compiled = [result("rm-1"), result("rm-2")]
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", side_effect=compiled),
        ):
            self.assertTrue(
                generate_rm(Configuration(environment="demo.md", tasks=["finish"], output="out.rm"))
            )
        self.assertEqual(self.critic.candidates, ["rm-1", "rm-2"])
        self.assertEqual(self.engine.tag_nodes, [("u0", "u1")])

    def test_labeling_context_keeps_node_order_beyond_ten_states(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.engine.tag_results = [tuple(f"description {index}" for index in range(11))]
        compiled = [
            CompilationResult(
                ENV,
                prop(),
                RewardMachineStructure(tuple(range(11)), 0, 10, (), ()),
                "rm-11",
            )
        ]
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", side_effect=compiled),
            patch("src.utils.generation_pipeline._preflight_labeling_bundles"),
            patch(
                "src.utils.generation_pipeline._write_labeling_bundles",
                return_value=(Path("out-bundle"),),
            ),
        ):
            self.assertTrue(
                generate_rm(
                    Configuration(
                        environment="demo.md", tasks=["finish"], output="out.rm", labeling=True
                    )
                )
            )
        context = self.critic.labeling_reviews[0]["state_descriptions_json"]
        self.assertLess(context.index('"u2"'), context.index('"u10"'))

    def test_trace_keeps_identified_state_descriptions(self):
        self.critic.verdicts = [CriticResult(True, "ok")]
        self.engine.tag_results = [("first stage", "task satisfied")]
        artifacts = []
        trace_dir = Path(self.log_directory.name) / "traces"
        trace_dir.mkdir()
        CONFIG = Configuration(environment="demo.md", tasks=["finish"], output="out.rm")
        CONFIG.trace_dir = trace_dir
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ),
            patch(
                "src.utils.generation_pipeline.derive_output_paths", return_value=(Path("out.rm"),)
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
        ):
            self.assertTrue(generate_rm(CONFIG, hooks=GenerationHooks(artifact=artifacts.append)))
        published = [
            item.value for item in artifacts if item.step is PipelineStep.STATE_DESCRIPTIONS
        ]
        self.assertEqual(published, [{"u0": "first stage", "u1": "task satisfied"}])
        tasks = load_step_trace((trace_dir / "out.json").read_text(encoding="utf-8"))
        self.assertIn('"u0": "first stage"', tasks[0]["steps"]["state_descriptions"])
        self.assertIn('"u1": "task satisfied"', tasks[0]["steps"]["state_descriptions"])

    def test_role_engines_are_created_once_and_reused(self):
        self.critic.verdicts = [
            CriticResult(False, "no"),
            CriticResult(True, "ok"),
            CriticResult(False, "no"),
            CriticResult(True, "ok"),
        ]
        CONFIG = Configuration(environment="demo.md", tasks=["one", "two"], output="batch.rm")
        with (
            patch(
                "scripts.generate_rm.setup_environment_and_engines",
                return_value=(ENV, self.engine, self.critic),
            ) as setup,
            patch(
                "src.utils.generation_pipeline.derive_output_paths",
                return_value=(Path("one.rm"), Path("two.rm")),
            ),
            patch("src.utils.generation_pipeline.save_results", self.saved),
            patch("scripts.generate_rm.translate_formulas", return_value=()),
            patch("scripts.generate_rm.build_compilation_result", return_value=result()),
        ):
            self.assertTrue(generate_rm(CONFIG))
        setup.assert_called_once()
        self.assertEqual(len(self.engine.histories), 4)
        self.assertEqual(len(self.engine.tag_nodes), 2)
        self.assertEqual(len(self.critic.candidates), 4)

    def test_compiler_setup_requires_and_separates_role_models(self):
        with TemporaryDirectory() as directory:
            environment_path = Path(directory) / "environment.md"
            environment_path.write_text(
                "# Demo\n## Propositions\n- `done`: Finished", encoding="utf-8"
            )
            CONFIG = Configuration(environment=environment_path, generator_model="generator")
            with (
                patch("src.utils.generation.get_engine", return_value=object()),
                self.assertRaisesRegex(ValueError, "critic model"),
            ):
                setup_environment_and_engines(CONFIG, Progress(GenerationHooks()))
            CONFIG = Configuration(
                environment=environment_path,
                generator_model="generator",
                critic_model="generator",
            )
            with (
                patch("src.utils.generation.get_engine", return_value=object()),
                self.assertRaisesRegex(ValueError, "must differ"),
            ):
                setup_environment_and_engines(CONFIG, Progress(GenerationHooks()))
            generator_engine, critic_engine = object(), object()
            CONFIG = Configuration(
                environment=environment_path,
                generator_model="generator",
                critic_model="critic",
            )
            with patch(
                "src.utils.generation.get_engine",
                side_effect=[generator_engine, critic_engine],
            ) as get_engine:
                _loaded, setup_generator, setup_critic = setup_environment_and_engines(
                    CONFIG, Progress(GenerationHooks())
                )
            self.assertIs(setup_generator, generator_engine)
            self.assertIs(setup_critic, critic_engine)
            self.assertEqual(
                [item.args[2] for item in get_engine.call_args_list],
                ["generator", "critic"],
            )
            CONFIG = Configuration(
                environment=environment_path,
                generator_model="generator",
                critic=False,
            )
            with patch(
                "src.utils.generation.get_engine", return_value=generator_engine
            ) as get_engine:
                _loaded, setup_generator, setup_critic = setup_environment_and_engines(
                    CONFIG, Progress(GenerationHooks())
                )
            self.assertIs(setup_generator, generator_engine)
            self.assertIsNone(setup_critic)
            self.assertEqual(get_engine.call_count, 1)


if __name__ == "__main__":
    unittest.main()
