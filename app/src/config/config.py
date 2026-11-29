"""Project configuration from CLI arguments and environment variables."""

import os
from dataclasses import dataclass, field, fields
from enum import StrEnum
from pathlib import Path
from types import UnionType
from typing import ClassVar, get_args
from urllib.parse import urlparse

import yaml
from maikol_utils.file_utils import make_dirs

LLM_PROVIDERS = ("openai", "opencode", "antigravity", "local")
# One level for the generator and the critic; each provider adapter maps it to its own option.
REASONING_LEVELS = ("none", "low", "medium", "high", "max")
DEFAULT_LLAMA_SERVER_PORT = "8934"


class PriorityLevel(StrEnum):
    """How a task clause is enforced: ``hard`` shapes the machine, ``soft`` only its rewards."""

    HARD = "hard"
    SOFT = "soft"


def _optional_path(value: Path | str | None) -> Path | None:
    return Path(value) if value is not None else None


def _numeric_type(annotation: object) -> type | None:
    # `int | None` and `float | None` fields are numeric too.
    options = get_args(annotation) if isinstance(annotation, UnionType) else (annotation,)
    return next((option for option in options if option in (int, float)), None)


def _coerce_number(numeric_type: type, value: object) -> int | float:
    # bool is an int subclass, so `true` would silently become 1.
    if isinstance(value, bool):
        raise TypeError(f"expected a number, got {value!r}")
    if numeric_type is float:
        return float(value)
    if isinstance(value, int):
        return value

    # Accept `3e5` or `3.0e5`, but never truncate a fraction such as 2.7.
    number = float(value)
    if not number.is_integer():
        raise ValueError(f"expected an integer, got {value!r}")
    return int(number)


ALGORITHMS = ("dqn", "ppo")
SUCCESS_MODES = ("env", "rm")
REWARD_SOURCES = ("rm", "env", "both", "env_rm_state")
RM_STATE_ENCODINGS = ("embedding", "one_hot", "none")
TASK_BUNDLE_KEYS = ("bundle", "name", "labeling_bundle", "env_kwargs", "success")
TASK_DRAWS = ("alternate",)
ENV_STAGE_KEYS = ("env_kwargs", "until")
STAGE_UNTIL_KEYS = ("served", "caught", "silenced", "episodes")
PPO_POSITIVE = (
    "ppo_num_envs",
    "ppo_num_steps",
    "ppo_num_minibatches",
    "ppo_update_epochs",
    "ppo_learning_rate",
    "ppo_max_grad_norm",
    "ppo_clip_coef",
)
PPO_NON_NEGATIVE = (
    "ppo_ent_coef",
    "ppo_vf_coef",
    "ppo_ent_decay_steps",
    "ppo_epsilon_start",
    "ppo_epsilon_decay_steps",
)
PPO_NUMBERS = (*PPO_POSITIVE, *PPO_NON_NEGATIVE, "ppo_gae_lambda")
PPO_FLAGS = ("ppo_anneal_lr", "ppo_clip_vloss", "ppo_norm_adv")


def _is_finite_number(value: object) -> bool:
    # NaN fails the comparison too, and bool is not a setting value.
    return (
        isinstance(value, int | float) and not isinstance(value, bool) and abs(value) < float("inf")
    )


def _check_task_draw(draw: str | None, has_tasks: bool) -> None:
    if draw is not None and draw not in TASK_DRAWS:
        raise ValueError(f"task_draw must be one of {', '.join(TASK_DRAWS)} or null")
    if draw is not None and not has_tasks:
        raise ValueError("task_draw needs task_bundles")


def _check_env_kwargs(value: object, where: str) -> None:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ValueError(f"{where} must be a mapping with string keys")


def _check_env_stages(stages: object) -> None:
    """Check ``env_stages``: a list of ``{env_kwargs, until}``; ``until`` must give ``served``."""
    if not isinstance(stages, list):
        raise ValueError("env_stages must be a list of mappings")
    for index, stage in enumerate(stages):
        where = f"env_stages[{index}]"
        if not isinstance(stage, dict) or set(stage) != set(ENV_STAGE_KEYS):
            raise ValueError(f"{where} must be a mapping with exactly {', '.join(ENV_STAGE_KEYS)}")
        _check_env_kwargs(stage["env_kwargs"], f"{where}.env_kwargs")
        until = stage["until"]
        if (
            not isinstance(until, dict)
            or "served" not in until
            or not (until.keys() <= set(STAGE_UNTIL_KEYS))
        ):
            raise ValueError(f"{where}.until must name served, and only {STAGE_UNTIL_KEYS}")
        if not all(_is_finite_number(value) and value >= 0 for value in until.values()):
            raise ValueError(f"{where}.until values must be finite numbers, 0 or more")
        episodes = until.get("episodes", 1)
        shares = (until.get("caught", 0), until.get("silenced", 0))
        if (
            not all(0 <= share <= 1 for share in shares)
            or not isinstance(episodes, int)
            or episodes < 1
        ):
            raise ValueError(
                f"{where}.until: caught and silenced are shares (0 to 1), episodes a whole number, "
                "1 or more"
            )


def _check_removed_keys(yaml_data: dict, config_path: Path) -> None:
    """Name the replacement of ``use_rm``, which a bare unknown-key error would not."""
    if "use_rm" in yaml_data:
        raise ValueError(
            f"{config_path}: use_rm was replaced by reward_source "
            f"({', '.join(REWARD_SOURCES)}); use_rm: false is reward_source: env"
        )


def _task_bundle(entry: object, index: int, no_rm: bool) -> dict:
    """Validate one ``task_bundles`` entry and convert its bundle paths to ``Path``.

    ``no_rm`` (``reward_source: env``): the entry is a task without a machine, named by ``name``.
    """
    where = f"task_bundles[{index}]"
    if not isinstance(entry, dict):
        raise ValueError(f"{where} must be a mapping")
    unknown = sorted(str(key) for key in entry.keys() - set(TASK_BUNDLE_KEYS))
    if unknown:
        raise ValueError(f"Unknown keys in {where}: {', '.join(unknown)}")
    if no_rm and (entry.get("name") is None or entry.get("bundle") is not None):
        raise ValueError(f"{where}: reward_source env takes a task name and no bundle")
    if not no_rm and entry.get("bundle") is None:
        raise ValueError(f"{where} needs a bundle")
    if entry.get("success", "env") not in SUCCESS_MODES:
        raise ValueError(f"{where}.success must be one of {', '.join(SUCCESS_MODES)}")
    _check_env_kwargs(entry.get("env_kwargs", {}), f"{where}.env_kwargs")

    converted = dict(entry)
    for key in ("bundle", "labeling_bundle"):
        if converted.get(key) is not None:
            converted[key] = Path(converted[key])
    return converted


# ================================ Graph defaults ================================


@dataclass(frozen=True)
class GraphStyle:
    """Sizing for rendered Reward Machine graphs, in SVG user units.

    Shared by the web graph export and the render_rm script. ``margin`` and
    ``arc_room`` are the blank space kept around the drawing; lower them for a
    tighter picture and raise them if labels feel crowded.

    States are circles of ``node_diameter`` that flow top to bottom in layers:
    ``node_gap`` is the least horizontal distance between two states in a layer
    and ``layer_gap`` spaces the layers. An edge label sits on a chip ``label_height``
    tall and ``label_padding`` plus ``label_char_width`` per character wide.
    """

    node_diameter: int = 64
    node_gap: int = 130  # least horizontal distance between states in a layer
    layer_gap: int = 120  # vertical spacing between layers
    margin: int = 60  # blank space around the drawing
    arc_room: int = 48  # extra right-side room for self-loops
    label_height: int = 18
    label_char_width: float = 6.2
    label_padding: int = 12

    def label_width(self, text: str) -> float:
        """Return the width of the label chip for ``text``."""
        return len(text) * self.label_char_width + self.label_padding


@dataclass
class Configuration:
    """Project settings: CLI options, an optional YAML run config, and the output folders."""

    # ======================================================================================
    #                                      PATHS
    # ======================================================================================

    WORKSPACE_PATH: ClassVar[Path] = Path(__file__).resolve().parents[3]
    DATA_PATH: ClassVar[Path] = WORKSPACE_PATH / "data"
    OUTPUT_PATH: ClassVar[Path] = WORKSPACE_PATH / "outputs"
    RM_PATH: ClassVar[Path] = OUTPUT_PATH / "RMs"
    TRACE_PATH: ClassVar[Path] = OUTPUT_PATH / "traces"
    REPORT_PATH: ClassVar[Path] = OUTPUT_PATH / "reports"
    MODELS_PATH: ClassVar[Path] = WORKSPACE_PATH / "models"
    CONFIG_PATH: ClassVar[Path] = WORKSPACE_PATH / "configs"
    LOGS_PATH: ClassVar[Path] = WORKSPACE_PATH / "logs"
    EMBEDDINGS_PATH: ClassVar[Path] = MODELS_PATH / "state_embeddings"

    # ======================================================================================
    #                                   REWARD MACHINE
    # ======================================================================================

    # Each candidate gets this many tagging requests. Every new Reward Machine candidate uses one
    # of ``attempts`` in both pipelines: an accepted one, a critic rejection and an invalid one
    # (content failure). A provider outage uses none: the round runs again, this many times in a
    # row at most, and then the run ends as a provider error.
    TAGGING_ATTEMPTS: ClassVar[int] = 3
    # A machine of more states is described in batches of at most this many states per request
    # (the small generator model miscounts a longer list; every bundle so far has 20 or fewer).
    TAGGING_BATCH_STATES: ClassVar[int] = 20
    OUTAGE_RETRIES: ClassVar[int] = 10
    ATTEMPT_LIMITS: ClassVar[range] = range(1, 11)
    # The only models that generate or repair benchmark labeling (the thesis' small pair).
    REPAIR_MODELS: ClassVar[tuple[str, ...]] = ("deepseek-v4.1-flash", "glm-5.3-flash")
    # The provider sometimes answers HTTP 400 at random; the same call is repeated this many
    # times, this far apart, before it counts as a failure. Repeats use no generation attempt.
    # A repeat uses a new provider session, because OpenCode's 400 sticks to the session.
    PROVIDER_RETRIES: ClassVar[int] = 10
    PROVIDER_RETRY_WAIT_S: ClassVar[float] = 1.0
    # A prompt carries a machine's text whole up to this many characters and a state list above
    # it (the critics, the labeling generator and the state tagger, which reads its batch's
    # states). The tables grow with the intersection of the clause automata (2.4M characters at 6
    # clauses, 7.2M at 7, 24M at 9 for shop-boil), and the model's window is 1M tokens.
    MACHINE_PROMPT_MAX_CHARS: ClassVar[int] = 200_000
    MAX_TASK_CLAUSES: ClassVar[int] = 25
    # The pay unit, in whole units: paid per stage a clause gets closer to done, and penalised
    # per stage back or newly owed; each clause counts the longest remaining path of its own DFA.
    # Every other pay is a multiple of it, so this is the one place that sets the scale.
    PROGRESS_REWARD: ClassVar[float] = 1.0
    TASK_COMPLETION_REWARD: ClassVar[float] = 10 * PROGRESS_REWARD
    WELL_REWARD: ClassVar[float] = -10 * PROGRESS_REWARD
    # A soft clause still pending on the finishing edge. A soft break's cost is the setting
    # ``soft_break_cost``.
    SOFT_PENDING_AT_FINISH_REWARD: ClassVar[float] = -5 * PROGRESS_REWARD
    # A compiled machine is judged where the environment ends an episode before its final state:
    # each stage a hard or soft clause still owes pays one of these, instead of
    # ``time_limit_penalty``. A goal is a hard promise.
    HARD_FAILED_REWARD: ClassVar[float] = -10 * PROGRESS_REWARD
    SOFT_FAILED_REWARD: ClassVar[float] = -5 * PROGRESS_REWARD
    # Promise cost (off by default): paid once on each step taken while a hard promise is open.
    PROMISE_COST_REWARD: ClassVar[float] = -0.1 * PROGRESS_REWARD

    # ============================== Runtime options ==============================

    environment: Path | None = None
    tasks: list[str] = field(default_factory=list)
    output: Path | None = None
    llm_provider: str | None = None
    model: str | None = None
    generator_model: str | None = None
    critic_model: str | None = None
    judge_model: str = "Qwen3-30B-A3B-Instruct-2507"
    mona_executable: str | None = None
    overwrite: bool = False
    critic: bool = True
    # generate-larm --mode arm-fm: the critic calls use the critic model instead of one model
    # for every role.
    arm_fm_critic: bool = False
    # A soft rule's break cost is paid at every new break (on) or once per episode (off).
    recurrent_soft_penalty: bool = True
    # A soft Absence's broken state folds into the satisfied state it equals: fewer states, the same
    # pay. It needs ``recurrent_soft_penalty`` on, and a bundle records it.
    fold_soft_absence: bool = True
    # On by default since 2026-11-21: after reward assignment, states that pay the same, lead to
    # the same states on every step and carry the same end facts are merged into one (fewer
    # states, the same pay). A bundle records it; one that records none was made with it off.
    minimize_machine: bool = True
    # What one soft break costs, in pay units (paid as a negative reward). 1: at 2.5 and above the
    # agents learned to idle (E2), and a stream of soft breaks is covered by the hard ceiling below.
    soft_break_cost: float = 1 * PROGRESS_REWARD
    # On by default: where soft rules repeat, the hard break (the edge into the well) costs one
    # progress unit more than the worst stream of soft breaks the run can discount
    # (``hard_break_price``), so breaking a hard rule never pays better than breaking soft ones.
    # Off, the hard break costs the flat ``WELL_REWARD`` (a stream of soft breaks can outweigh it).
    # It needs the run's ``gamma``, the level's step limit and how many soft rules can break on
    # one step (``soft_breaks_per_step``: it depends on the environment and the task, so the user
    # sets it), which a bundle records so ``train-rl`` can refuse another run. ``step_limit`` None:
    # the commands read it from ``gym_id`` and ``env_kwargs`` (``configured_step_limit``).
    hard_ceiling: bool = True
    step_limit: int | None = None
    soft_breaks_per_step: int = 1
    # Reward switches for the ablation: off, a term pays 0 (completion is never switched off).
    # Progress; the well's flat price (the well stays a rejecting sink); a soft rule's break; a
    # soft rule still pending at the finish; the end judgment (each stage a clause still owes
    # penalised where the environment ends the episode, also on the edges into the well).
    reward_progress: bool = True
    reward_well: bool = True
    reward_soft_break: bool = True
    reward_soft_pending: bool = True
    # Off by default (D2): the end judgment and the owed penalty on the well edges. To switch them
    # on by default, flip this one line.
    reward_end_judgment: bool = False
    # Off by default.
    reward_promise_cost: bool = False
    reasoning: str = "max"
    attempts: int = 3
    labeling: bool = False
    state_descriptions: bool = True
    # On by default since 2026-11-22 (user): the state tagger also reads what the critic reads beside
    # its own inputs (the clause template guide, the compiler clues and the compiler warnings). On 6
    # bundles with an off state text, 3 runs each, it cut off texts from 11 of 18 runs to 5 of 18.
    # Bundles made before then were tagged with it off.
    tagger_critic_info: bool = True
    embeddings: bool = False
    # None means the local llama-server on LLAMA_SERVER_PORT; see llama_server_command.
    embedding_endpoint: str | None = None
    embedding_model: str = "nomic-embed-text"
    embedding_revision: str = (
        "sha256:970aa74c0a90ef7482477cf803618e776e173c007bf957f635f1015bfcfef0e6"
    )
    embedding_context: bool = False
    embedding_timeout: float = 30.0
    svg: bool = False
    svg_dir: Path | None = None
    html: bool = False  # render-rm: also write an interactive .html beside each SVG
    steps_report: Path | None = None
    trace_dir: Path | None = None
    seed: int = 42
    mode: str = "arm-fm"
    bundle: Path | None = None
    manifests: list[Path] = field(default_factory=list)
    domain: str | None = None
    task_manifest: Path | None = None
    rm_file: Path | None = None
    reference: Path | None = None  # import-paper-bundle: clone of the authors' repository
    paper_env: str | None = None  # import-paper-bundle: released environment name
    paper_sources: Path | None = None  # generate-larm --mode paper: its paper-sources.json
    draws: int = 3  # generate-larm --mode paper: independent generations

    # ============================ Suite runs (run-suite) ============================
    suite: Path | None = None  # a benchmark runs.yaml
    suite_output: Path | None = None  # aggregate-suite: folder for results.csv, results.json
    suite_parallel: int = 1  # most train-rl children at once
    suite_max_ram_gb: float | None = None  # None: only the free RAM limits new runs
    suite_time_box_min: float | None = None  # None: the runs.yaml value, else no time box
    suite_retry_timed_out: bool = False
    suite_dry_run: bool = False  # list what would run; start nothing, write nothing

    # ======================= Labeling repair (repair-labeling) =======================
    repair_iterations: int = 10  # repair rounds per bundle before it stays unfixed
    repair_parallel: int = 10  # bundles repaired (or labeling-regenerated) at once
    repair_walk_layouts: int = 40  # layouts per block of random walks a labeling is replayed on

    # ============================== Training (train-rl) ==============================
    # A YAML run config overrides these; defaults follow ARM-FM Table 5.

    yaml_config_name: str | None = None
    exp_name: str = "dqn"
    gym_id: str | None = None
    env_family: str = "minigrid"
    observation: str = "symbolic"
    layout: str = "fixed"
    layout_seed: int | None = None  # None means the run seed
    labeling_bundle: Path | None = None
    # The learner's reward: ``rm`` the RM reward alone, ``both`` environment + RM reward, ``env``
    # the plain environment with no RM, ``env_rm_state`` the environment reward with the RM run
    # beside it only for its state input (it pays nothing and ends no episode; an ablation). The
    # flag is run-wide.
    reward_source: str = "rm"
    # Added to the RM reward on the step where the time limit ends an episode the RM did not (0 or
    # negative; the default is half a completion, in pay units). A machine with an end judgment
    # pays that judgment instead.
    time_limit_penalty: float = -5 * PROGRESS_REWARD
    # How the learner sees the machine state: ``embedding`` the text embedding of the state
    # (``rm_embedding``), ``one_hot`` one slot per state, in sorted state-name order (``rm_state``).
    # ``one_hot`` is a diagnostic input, not an arm. ``none`` hides the state: the RM pays, the
    # policy sees the image alone (an ablation).
    rm_state_encoding: str = "embedding"
    env_kwargs: dict = field(default_factory=dict)  # keyword arguments of gym.make
    # The worlds a PPO run plays before its final one (``env_kwargs``): a list of ``env_kwargs``
    # (shop attributes set over the final world's) and ``until`` (when to move on), see
    # ``arm_fm/curriculum.py``. Empty: the run plays one world. Saved in ``config.yaml`` only if set.
    env_stages: list[dict] = field(default_factory=list)
    algorithm: str = "dqn"
    # Which rule counts an episode as a success: the environment's own (``env``) or RM
    # acceptance (``rm``).
    success: str = "env"
    # Several tasks in one run: entries of ``bundle`` plus optional ``labeling_bundle``,
    # ``env_kwargs`` and ``success``. Mutually exclusive with ``bundle``. With ``reward_source:
    # env`` an entry is a ``name`` plus its ``env_kwargs``, a task without a machine.
    task_bundles: list[dict] = field(default_factory=list)
    # How a multi-task run picks each episode's task: None draws it from a seeded RNG, ``alternate``
    # cycles the ``task_bundles`` in order, each training env starting one entry after the last.
    task_draw: str | None = None
    # Start a PPO run from a finished run's weights: that run's folder (it holds ``agent.pt``).
    # The optimizer, schedules and counters start fresh; PPO keeps no normalization statistics.
    init_from: Path | None = None
    # Evaluation only (test-rl --shuffle-embeddings): permute the state embeddings of the machine
    # among its states with this seed. Not a training setting, so a run's config.yaml omits it.
    shuffle_embeddings_seed: int | None = None
    # Evaluation only (test-rl --model): the PPO model to test, ``final`` (``agent.pt``) or the
    # ``last`` / ``best`` one a run keeps at its periodic evaluations. Not a training setting.
    test_model: str = "final"

    total_timesteps: int = 300_000
    learning_rate: float = 1e-4
    buffer_size: int = 1_000_000
    gamma: float = 0.99
    tau: float = 1.0
    target_network_frequency: int = 2_500
    batch_size: int = 32
    start_e: float = 1.0
    end_e: float = 0.01
    exploration_fraction: float = 0.35
    learning_starts: int = 80_000
    train_frequency: int = 4
    # Double DQN: the online network picks the next action, the target network values it.
    double_q: bool = False

    eval_frequency: int = 10_000
    eval_episodes: int = 10
    final_eval_episodes: int = 100
    eval_epsilon: float = 0.0
    # PPO evaluation plays the policy's most likely action instead of sampling one.
    eval_greedy: bool = False
    eval_seed_base: int = 1_000_000
    success_threshold: float = 0.9
    cuda: bool = True
    torch_deterministic: bool = True

    # PPO (ARM-FM Table 6); ``gamma`` is shared with DQN.
    ppo_num_envs: int = 4
    ppo_num_steps: int = 128
    ppo_num_minibatches: int = 4
    ppo_update_epochs: int = 4
    ppo_learning_rate: float = 5e-5
    ppo_anneal_lr: bool = True
    ppo_max_grad_norm: float = 0.5
    ppo_gae_lambda: float = 0.95
    ppo_clip_coef: float = 0.2
    ppo_clip_vloss: bool = True
    ppo_norm_adv: bool = True
    ppo_ent_coef: float = 0.01
    ppo_vf_coef: float = 0.5
    # PPO exploration variants; each default leaves training unchanged.
    # Entropy bonus falls linearly from ppo_ent_coef_start (None: ppo_ent_coef) to ppo_ent_coef
    # over ppo_ent_decay_steps env steps (0: no schedule).
    ppo_ent_coef_start: float | None = None
    ppo_ent_decay_steps: int = 0
    # Forced random start: actions come from (1 - eps) * policy + eps / n_actions, with eps falling
    # linearly from ppo_epsilon_start to 0 over ppo_epsilon_decay_steps env steps (0: off).
    ppo_epsilon_start: float = 0.0
    ppo_epsilon_decay_steps: int = 0

    def __post_init__(self) -> None:
        # The YAML loads first so its path values get the same Path conversion.
        if self.yaml_config_name:
            self._load_yaml_configuration(self.yaml_config_name)
        self._resolve_paths()
        self._validate_training()
        self._resolve_models()
        self._validate_embeddings()
        self._validate_generation()

    def _load_yaml_configuration(self, yaml_file: str) -> None:
        """Set fields from a YAML run config under CONFIG_PATH, or from an existing path.

        The YAML is applied in ``__post_init__``, so it overrides constructor and CLI values for
        the same fields (YAML wins). ``seed`` is CLI-only and rejected here. Only dataclass
        fields are accepted, and a field whose type excludes ``None`` needs a value. Numeric
        fields are coerced because YAML reads ``1e-4`` and ``3e5`` (no dot) as strings.

        Raises:
            ValueError: If the root is not a mapping, a key is unknown or ``seed``, or a value
                does not fit its field. The message names the file.
        """
        config_path = self.CONFIG_PATH / yaml_file
        if not config_path.is_file():
            config_path = Path(yaml_file)
        with config_path.open(encoding="utf-8") as file:
            yaml_data = yaml.safe_load(file)

        if yaml_data is None:  # empty file
            yaml_data = {}
        if not isinstance(yaml_data, dict):
            raise ValueError(f"{config_path} must be a YAML mapping")

        _check_removed_keys(yaml_data, config_path)
        field_types = {item.name: item.type for item in fields(self)}
        unknown = sorted(str(key) for key in yaml_data.keys() - field_types.keys())
        if unknown:
            raise ValueError(f"Unknown keys in {config_path}: {', '.join(unknown)}")
        if "seed" in yaml_data:
            raise ValueError(f"{config_path} must not set seed; pass --seed instead")

        for key, value in yaml_data.items():
            annotation = field_types[key]
            if value is None and type(None) not in get_args(annotation):
                raise ValueError(f"{config_path}: {key} needs a value")

            numeric_type = _numeric_type(annotation)
            if value is None or numeric_type is None:
                setattr(self, key, value)
                continue
            try:
                number = _coerce_number(numeric_type, value)
            except (TypeError, ValueError) as error:
                raise ValueError(f"{config_path}: invalid {key}: {error}") from error
            setattr(self, key, number)

    def _resolve_paths(self) -> None:
        # Keep every derived output folder under the configured root.
        output_root = Path(self.OUTPUT_PATH)
        self.RM_PATH = output_root / "RMs"
        self.TRACE_PATH = output_root / "traces"
        self.REPORT_PATH = output_root / "reports"
        self.EMBEDDINGS_PATH = Path(self.MODELS_PATH) / "state_embeddings"
        make_dirs(
            [
                self.DATA_PATH,
                self.OUTPUT_PATH,
                self.RM_PATH,
                self.TRACE_PATH,
                self.REPORT_PATH,
                self.MODELS_PATH,
                self.LOGS_PATH,
                self.EMBEDDINGS_PATH,
            ]
        )

        self.environment = _optional_path(self.environment)
        self.output = _optional_path(self.output)
        if self.output is not None and self.output.name != str(self.output):
            raise ValueError("--output must be a file name without a directory")
        self.bundle = _optional_path(self.bundle)
        self.labeling_bundle = _optional_path(self.labeling_bundle)
        self.init_from = _optional_path(self.init_from)
        self.task_manifest = _optional_path(self.task_manifest)
        self.rm_file = _optional_path(self.rm_file)
        self.reference = _optional_path(self.reference)
        self.paper_sources = _optional_path(self.paper_sources)
        self.steps_report = _optional_path(self.steps_report)
        self.suite = _optional_path(self.suite)
        self.suite_output = _optional_path(self.suite_output)
        self.trace_dir = _optional_path(self.trace_dir)
        self.manifests = [Path(path) for path in self.manifests]
        self.svg_dir = Path(self.svg_dir) if self.svg_dir is not None else self.OUTPUT_PATH / "svgs"

    def _validate_training(self) -> None:
        if self.algorithm not in ALGORITHMS:
            raise ValueError(
                f"algorithm must be one of {', '.join(ALGORITHMS)}: {self.algorithm!r}"
            )
        if self.success not in SUCCESS_MODES:
            raise ValueError(f"success must be one of {', '.join(SUCCESS_MODES)}: {self.success!r}")
        if self.reward_source not in REWARD_SOURCES:
            raise ValueError(
                f"reward_source must be one of {', '.join(REWARD_SOURCES)}: {self.reward_source!r}"
            )
        if self.reward_source == "env" and self.success == "rm":
            raise ValueError("success: rm needs a Reward Machine; reward_source: env has none")
        if not _is_finite_number(self.time_limit_penalty) or self.time_limit_penalty > 0:
            raise ValueError(
                "time_limit_penalty must be a finite number, 0 or negative: "
                f"{self.time_limit_penalty}"
            )
        _check_env_kwargs(self.env_kwargs, "env_kwargs")
        _check_env_stages(self.env_stages)
        if self.env_stages and (self.algorithm != "ppo" or self.task_bundles):
            raise ValueError("env_stages needs algorithm: ppo and no task_bundles")

        if not isinstance(self.task_bundles, list):
            raise ValueError("task_bundles must be a list of mappings")
        if self.task_bundles and self.bundle is not None:
            raise ValueError("task_bundles and bundle are mutually exclusive")
        no_rm = self.reward_source == "env"
        self.task_bundles = [
            _task_bundle(entry, index, no_rm) for index, entry in enumerate(self.task_bundles)
        ]
        _check_task_draw(self.task_draw, bool(self.task_bundles))
        self._validate_rm_state_encoding()
        self._validate_ppo()

    def _validate_rm_state_encoding(self) -> None:
        if self.rm_state_encoding not in RM_STATE_ENCODINGS:
            raise ValueError(
                f"rm_state_encoding must be one of {', '.join(RM_STATE_ENCODINGS)}: "
                f"{self.rm_state_encoding!r}"
            )
        if self.rm_state_encoding == "embedding":
            return
        name = f"rm_state_encoding: {self.rm_state_encoding}"
        if self.algorithm != "ppo":
            raise ValueError(f"{name} is for PPO; set algorithm: ppo")
        if self.reward_source == "env":
            raise ValueError(
                f"{name} needs a Reward Machine; reward_source: env has none; set reward_source: rm"
            )
        if self.shuffle_embeddings_seed is not None:
            raise ValueError(f"{name} has no embeddings to shuffle; drop shuffle_embeddings_seed")
        if self.rm_state_encoding == "one_hot" and self.task_bundles:
            raise ValueError("rm_state_encoding: one_hot needs a single machine; drop task_bundles")

    def _validate_ppo(self) -> None:
        not_finite = [name for name in PPO_NUMBERS if not _is_finite_number(getattr(self, name))]
        if not_finite:
            raise ValueError(f"These PPO settings must be finite numbers: {', '.join(not_finite)}")
        not_positive = [name for name in PPO_POSITIVE if getattr(self, name) <= 0]
        if not_positive:
            raise ValueError(f"These PPO settings must be positive: {', '.join(not_positive)}")
        negative = [name for name in PPO_NON_NEGATIVE if getattr(self, name) < 0]
        if negative:
            raise ValueError(f"These PPO settings must not be negative: {', '.join(negative)}")
        not_flags = [name for name in PPO_FLAGS if not isinstance(getattr(self, name), bool)]
        if not_flags:
            raise ValueError(f"These PPO settings must be true or false: {', '.join(not_flags)}")
        if not 0 <= self.ppo_gae_lambda <= 1:
            raise ValueError("ppo_gae_lambda must be between 0 and 1")
        if (self.ppo_num_envs * self.ppo_num_steps) % self.ppo_num_minibatches:
            raise ValueError("ppo_num_envs * ppo_num_steps must divide by ppo_num_minibatches")
        self._validate_ppo_exploration()

    def _validate_ppo_exploration(self) -> None:
        if self.ppo_ent_coef_start is not None and not _is_finite_number(self.ppo_ent_coef_start):
            raise ValueError("ppo_ent_coef_start must be a finite number or null")
        if self.ppo_ent_decay_steps and (self.ppo_ent_coef_start or 0) < self.ppo_ent_coef:
            raise ValueError("ppo_ent_decay_steps needs ppo_ent_coef_start at least ppo_ent_coef")
        if not 0 <= self.ppo_epsilon_start <= 1:
            raise ValueError("ppo_epsilon_start must be between 0 and 1")
        if bool(self.ppo_epsilon_start) != bool(self.ppo_epsilon_decay_steps):
            raise ValueError("ppo_epsilon_start and ppo_epsilon_decay_steps go together")

    def _validate_generation(self) -> None:
        if self.reasoning not in REASONING_LEVELS:
            raise ValueError(
                f"reasoning must be one of {', '.join(REASONING_LEVELS)}: {self.reasoning!r}"
            )
        if self.attempts not in self.ATTEMPT_LIMITS:
            raise ValueError(
                f"attempts must be between {self.ATTEMPT_LIMITS.start} and "
                f"{self.ATTEMPT_LIMITS.stop - 1}: {self.attempts!r}"
            )
        if not self.state_descriptions and (self.labeling or self.embeddings):
            raise ValueError(
                "Labeling and embeddings need state descriptions; enable --state-descriptions"
            )

    def _resolve_models(self) -> None:
        # dotenv already strips inline `# comments` from unquoted .env values.
        self.llm_provider = (
            self.llm_provider or os.environ.get("LLM_PROVIDER") or "openai"
        ).lower()
        if self.llm_provider not in LLM_PROVIDERS:
            raise ValueError(f"Unsupported LLM_PROVIDER: {self.llm_provider!r}")

        # An explicit --model beats the role variables; the provider model is the fallback.
        prefix = self.llm_provider.upper()
        provider_model = os.environ.get(f"{prefix}_MODEL")
        self.generator_model = (
            self.generator_model
            or self.model
            or os.environ.get(f"{prefix}_MODEL_GENERATOR")
            or provider_model
        )
        self.critic_model = self.critic_model or os.environ.get(f"{prefix}_MODEL_CRITIC")
        self.model = self.model or provider_model
        self.mona_executable = self.mona_executable or os.environ.get("MONA_EXECUTABLE") or "mona"

    def _validate_embeddings(self) -> None:
        port = os.environ.get("LLAMA_SERVER_PORT") or DEFAULT_LLAMA_SERVER_PORT
        self.embedding_endpoint = (
            self.embedding_endpoint or f"http://127.0.0.1:{port}/v1/embeddings"
        ).strip()
        self.embedding_model = (self.embedding_model or "").strip()
        self.embedding_revision = (self.embedding_revision or "").strip()
        if not self.embeddings:
            return

        if not self.embedding_endpoint.startswith(("http://", "https://")):
            raise ValueError(
                f"Embedding endpoint must be an http(s) URL: {self.embedding_endpoint!r}"
            )
        if not self.embedding_model:
            raise ValueError("Embedding model must be nonempty when embeddings are enabled")
        if not self.embedding_revision:
            raise ValueError("Embedding revision must be nonempty when embeddings are enabled")
        if self.embedding_timeout <= 0:
            raise ValueError("Embedding timeout must be positive when embeddings are enabled")

    def llama_server_command(self) -> str:
        """Return the llama-server command that serves ``embedding_endpoint``.

        The binary and GGUF paths come from ``LLAMA_SERVER_BIN`` and ``LLAMA_SERVER_MODEL``.
        """
        port = urlparse(self.embedding_endpoint).port
        binary = os.environ.get("LLAMA_SERVER_BIN") or "llama-server"
        model = os.environ.get("LLAMA_SERVER_MODEL") or "<path/to/nomic-embed-text.gguf>"
        return (
            f"{binary} -m {model} --host 127.0.0.1 --port {port}"
            f" --embedding --pooling mean --alias {self.embedding_model}"
            " --n-gpu-layers 99 --ctx-size 2048"
        )
