"""Zombie lanes with cacti that stun: FARM against training with no RM (no training, no model call).

The runs are the thesis's last lanes version (Section "The zombie lanes", paragraph "Cacti that
stun"): cacti stand on the grass from the start, a cactus the agent steps on stuns it for two steps,
and a zombie through the top lane ends the episode. Boards 9x9, 9x7 and 9x5 are lane spacing 4, 3
and 2. Three run groups are reported: FARM (``lanes-plants``), training with no RM on the kill
reward (``lanes-plants-no-rm-kill``) and the same without the early end
(``lanes-plants-no-rm-kill-noend``). The run groups with a breach penalty and ``lanes-plants-both``
exist but are not reported and are not read here.

A run passes at judged success 0.8 or more; a task is learned by a method when at least 2 of its 3
runs pass (thesis, "When a task is learned"). Training with no RM has no machine, so the same 3
agents are judged on both tasks.

Two modes.
``collect`` reads ``outputs/runs/``: it copies each run's ``judge.json`` into ``evidence/judge/``,
counts the events of every judged episode from the saved traces (the judge file holds no event
counts) and writes ``evidence/runs.json``.
The default mode reads only ``evidence/``: it checks the judge copies against ``runs.json``,
prints the tables and sets the thesis's statements about these runs beside the figures.

Run from the repository root, inside RM_RL_env:
    python -P docs/paper/lanes-cacti/check/lanes_cacti.py
    python -P docs/paper/lanes-cacti/check/lanes_cacti.py collect
"""

import argparse
import json
import shutil
from pathlib import Path
from typing import NamedTuple

import yaml

ENTRY = Path(__file__).resolve().parents[1]
EVIDENCE = ENTRY / "evidence"
REPO = ENTRY.parents[2]
RUNS = REPO / "outputs" / "runs"

SEEDS = (1, 2, 3)
SEED_BASE, EPISODES = 2_000_000, 100  # the judge's test seeds: SEED_BASE + episode
PASS_AT, LEARNED_AT = 0.8, 2  # thesis sec:eval-learned: a run passes at 0.8, a task at 2 runs of 3
STEPS_PER_CELL = 1_500_000  # total_timesteps of every run
ROWS_OF_BOARD = {4: 9, 3: 7, 2: 5}  # lane_spacing -> rows of the 9-column board
TASKS = {"guard": "Only the top lane", "rules": "The top lane and the others"}
# label key -> the event name in the traces' per-step labels
EVENTS = {
    "kills": "zombie_killed",
    "top": "top_breach",
    "side": "side_breach",
    "cacti": "plant_trampled",
}
ABOUT = 5.0  # points: the thesis says "about" for its fractions; within this it counts as matching
ALMOST_EVERY = 95.0  # percent of episodes: how the check reads "almost every judged episode"


class Method(NamedTuple):
    """A run group: folders are ``<group>__<task id>__<arm>__ppo``."""

    key: str
    label: str
    group: str
    task_id: str  # with {task} and {spacing}
    arm: str
    reward_source: str
    early_end: bool


METHODS = (
    Method(
        "farm",
        "FARM",
        "bench__lanes-plants",
        "lanes-{task}-plants-spacing{spacing}",
        "farm",
        "rm",
        True,
    ),
    Method(
        "no-rm",
        "No RM",
        "bench__lanes-plants-no-rm-kill",
        "lanes-{task}-plants-spacing{spacing}",
        "no-rm",
        "env",
        True,
    ),
    Method(
        "no-rm-noend",
        "No RM, no early end",
        "bench__lanes-plants-no-rm-kill-noend",
        "lanes-{task}-plants-noend-spacing{spacing}",
        "no-rm",
        "env",
        False,
    ),
)
BY_KEY = {method.key: method for method in METHODS}

# Table "Who learns in the zombie lanes", block C, of paper/plantillatfg.tex: 1 learned, 0 not
# learned, on the 9x9, 9x7 and 9x5 boards. The thesis gives no mark for no RM without the early end.
THESIS_MARKS = {
    "guard": {"farm": (1, 1, 1), "no-rm": (1, 1, 1)},
    "rules": {"farm": (0, 0, 1), "no-rm": (1, 1, 1)},
}


def board(spacing: int) -> str:
    """The board's name as the thesis writes it."""
    return f"9\N{MULTIPLICATION SIGN}{ROWS_OF_BOARD[spacing]}"


def run_folder(method: Method, task: str, spacing: int) -> Path:
    """The run group folder of one task on one board."""
    task_id = method.task_id.format(task=task, spacing=spacing)
    return RUNS / f"{method.group}__{task_id}__{method.arm}__ppo"


# ======================================================================================
#                                       COLLECT
# ======================================================================================


def seed_folders(group_folder: Path) -> dict[int, Path]:
    """The judged seed folders of a run group, by seed (``seed1-<stamp>`` and so on)."""
    folders = {
        int(folder.name.split("-")[0].removeprefix("seed")): folder
        for folder in group_folder.glob("seed*-*")
        if folder.is_dir() and (folder / "judge.json").exists()
    }
    assert sorted(folders) == list(SEEDS), f"{group_folder.name}: seeds {sorted(folders)}"
    return folders


def check_config(config: dict, method: Method, task: str, spacing: int) -> None:
    """The run trained on the world and reward its group says."""
    env = {
        "lane_spacing": spacing,
        "fixed_plants": True,
        "end_on_top_breach": method.early_end,
        "plant_stun_steps": 2,
    }
    name = f"{method.key} {task} {spacing}"
    assert config["env_kwargs"] == env, f"{name}: env_kwargs {config['env_kwargs']}"
    assert config.get("reward_source", "rm") == method.reward_source, f"{name}: reward_source"
    assert config["total_timesteps"] == STEPS_PER_CELL, f"{name}: total_timesteps"
    assert config["algorithm"] == "ppo", f"{name}: algorithm"
    if method.key == "farm":
        assert config["bundle"].endswith(f"forcing/bundles/farm/lanes-{task}"), f"{name}: bundle"


def episode_counts(labels: list[dict[str, bool]]) -> dict[str, int]:
    """Steps of one episode on which each event holds (each cactus dies on the step it is trampled)."""
    return {key: sum(bool(step.get(name)) for step in labels) for key, name in EVENTS.items()}


def check_early_end(folder: Path, labels: list[list[dict[str, bool]]]) -> None:
    """With the early end, an episode with a top-lane breach stops on the step of its only breach."""
    for trace in labels:
        breaches = [bool(step.get("top_breach")) for step in trace]
        assert sum(breaches) == 0 or (sum(breaches) == 1 and breaches[-1]), (
            f"{folder.name}: a trace goes on after a top-lane breach"
        )


def read_episodes(folder: Path, judge: dict, early_end: bool) -> list[dict[str, int]]:
    """Event counts of the 100 judged episodes, read from the saved traces."""
    assert judge["episodes"] == EPISODES, f"{folder.name}: episodes"
    seeds = [episode["reset_seed"] for episode in judge["per_episode"]]
    assert seeds == list(range(SEED_BASE, SEED_BASE + EPISODES)), f"{folder.name}: reset seeds"
    labels = [
        json.loads((folder / episode["file"]).read_text())["labels"]
        for episode in judge["per_episode"]
    ]
    lengths = [episode["length"] for episode in judge["per_episode"]]
    assert [len(trace) for trace in labels] == lengths, f"{folder.name}: trace lengths"
    if early_end:
        check_early_end(folder, labels)
    return [episode_counts(trace) for trace in labels]


def check_against_test(folder: Path, episodes: list[dict[str, int]]) -> None:
    """The recount equals the per-episode event means of the run's test.json (it omits a mean of 0)."""
    test = json.loads((folder / "test.json").read_text())
    for key, name in EVENTS.items():
        mean = sum(episode[key] for episode in episodes) / EPISODES
        assert abs(mean - test.get(f"events_{name}", 0.0)) < 0.0051, (
            f"{folder.name}: {name} against test.json"
        )


def collect_run(method: Method, task: str, spacing: int, seed: int, folder: Path) -> dict:
    """One run: its evidence row; its judge file is copied into ``evidence/judge/``."""
    check_config(yaml.safe_load((folder / "config.yaml").read_text()), method, task, spacing)
    judge = json.loads((folder / "judge.json").read_text())
    assert judge["id"].startswith(f"lanes-{task}-plants"), f"{folder.name}: card {judge['id']}"
    episodes = read_episodes(folder, judge, method.early_end)
    check_against_test(folder, episodes)
    successes = sum(bool(episode["judged_success"]) for episode in judge["per_episode"])
    assert round(successes / EPISODES, 2) == judge["mean_judged_success"], f"{folder.name}: success"
    copy = Path("judge") / method.key / f"{task}-9x{ROWS_OF_BOARD[spacing]}-seed{seed}.json"
    (EVIDENCE / copy).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(folder / "judge.json", EVIDENCE / copy)
    shared = folder / "shared-run.json"
    return {
        "method": method.key,
        "task": task,
        "spacing": spacing,
        "board": f"9x{ROWS_OF_BOARD[spacing]}",
        "seed": seed,
        "folder": f"{folder.parent.name}/{folder.name}",
        "shared_owner": json.loads(shared.read_text())["owner_exp_name"]
        if shared.exists()
        else None,
        "judge_copy": copy.as_posix(),
        "successes": successes,
        "cannot_start": judge["mean_cannot_start"],
        "mean_length": judge["mean_length"],
        "event_steps": {k: sum(episode[k] for episode in episodes) for k in EVENTS},
        "episodes_with": {k: sum(episode[k] > 0 for episode in episodes) for k in EVENTS},
        "max_cacti": max(episode["cacti"] for episode in episodes),
    }


def collect() -> None:
    """Rebuild ``evidence/runs.json`` and ``evidence/judge/`` from ``outputs/runs/``."""
    rows = []
    for method in METHODS:
        for spacing in ROWS_OF_BOARD:
            for task in TASKS:
                folders = seed_folders(run_folder(method, task, spacing))
                rows += [collect_run(method, task, spacing, seed, folders[seed]) for seed in SEEDS]
    heads = {
        yaml.safe_load((RUNS / row["folder"]).joinpath("config.yaml").read_text())["git_head"]
        for row in rows
    }
    document = {
        "about": "Per-run figures of the zombie lanes with cacti that stun; rebuilt by "
        "`check/lanes_cacti.py collect`. event_steps: steps of the 100 judged episodes on which "
        "the event held (kills, top and side lane breaches, cacti trampled); episodes_with: "
        "episodes of the 100 with at least one.",
        "episodes": EPISODES,
        "git_head": sorted(heads),
        "runs": rows,
    }
    (EVIDENCE / "runs.json").write_text(json.dumps(document, indent=1) + "\n")
    print(f"collected {len(rows)} runs into {EVIDENCE.relative_to(REPO)}")


# ======================================================================================
#                                        SHOW
# ======================================================================================


def pick(rows: list[dict], method: str, task: str, spacing: int | None = None) -> list[dict]:
    """The runs of one method and task (on one board, when ``spacing`` is given)."""
    return [
        row
        for row in rows
        if row["method"] == method and row["task"] == task and spacing in (None, row["spacing"])
    ]


def percent(part: float, whole: float) -> float:
    """``part`` as a share of ``whole``, in percent."""
    return 100 * part / whole


def check_judge_copies(rows: list[dict]) -> None:
    """The judge copies hold the successes ``runs.json`` states (recounted per episode)."""
    for row in rows:
        judge = json.loads((EVIDENCE / row["judge_copy"]).read_text())
        successes = sum(bool(episode["judged_success"]) for episode in judge["per_episode"])
        assert successes == row["successes"], f"{row['judge_copy']}: successes"
        assert round(successes / EPISODES, 2) == judge["mean_judged_success"], row["judge_copy"]


def passes(row: dict) -> bool:
    """A run passes at judged success 0.8 or more."""
    return row["successes"] / EPISODES >= PASS_AT


def learned(runs: list[dict]) -> bool:
    """A task is learned when at least 2 of its 3 runs pass."""
    assert len(runs) == len(SEEDS)
    return sum(passes(run) for run in runs) >= LEARNED_AT


def table(header: list[str], body: list[list[str]]) -> None:
    """Print a plain-text table with aligned columns."""
    lines = [header, *body]
    widths = [max(len(line[i]) for line in lines) for i in range(len(header))]
    for line in lines:
        print("  ".join(cell.ljust(width) for cell, width in zip(line, widths, strict=True)))
    print()


def show_learned(rows: list[dict]) -> None:
    """Table 1: judged success of every run and whether the task is learned."""
    print("Judged success of runs 1, 2, 3 (%), and learned (runs passing, of 3)")
    header = ["task", "board"]
    for method in METHODS:
        header += [method.label, "learned"]
    body = []
    for task, name in TASKS.items():
        for spacing in ROWS_OF_BOARD:
            line = [name, board(spacing)]
            for method in METHODS:
                runs = pick(rows, method.key, task, spacing)
                scores = " ".join(f"{percent(run['successes'], EPISODES):5.1f}" for run in runs)
                line += [scores, f"{'yes' if learned(runs) else 'no'} ({sum(map(passes, runs))})"]
            body.append(line)
    table(header, body)


def pooled(runs: list[dict]) -> list[str]:
    """Per-episode means over the runs, the shares of episodes and the episode length."""
    n = len(runs) * EPISODES
    mean = {k: sum(run["event_steps"][k] for run in runs) / n for k in EVENTS}
    share = {k: percent(sum(run["episodes_with"][k] for run in runs), n) for k in EVENTS}
    steps = sum(run["mean_length"] for run in runs) / len(runs)
    return [
        f"{mean['kills']:.2f}",
        f"{mean['top']:.2f}",
        f"{mean['side']:.2f}",
        f"{mean['cacti']:.2f}",
        f"{100 - share['cacti']:.1f}%",
        f"{share['side']:.1f}%",
        f"{share['top']:.1f}%",
        f"{steps:.1f}",
    ]


def show_counts(rows: list[dict]) -> None:
    """Table 2: per-episode counts pooled over the 3 runs (the same agents serve both tasks)."""
    print("Per judged episode, mean of the 3 runs (300 episodes)")
    header = ["board", "method", "task", "kills", "top", "side", "cacti"]
    header += ["no cactus", "side breach", "top breach", "steps"]
    body = []
    for spacing in ROWS_OF_BOARD:
        for method in METHODS:
            tasks = TASKS if method.key == "farm" else ("guard",)
            for task in tasks:
                label = TASKS[task] if method.key == "farm" else "both tasks"
                runs = pick(rows, method.key, task, spacing)
                body.append([board(spacing), method.label, label, *pooled(runs)])
    table(header, body)


def check_shared(rows: list[dict]) -> int:
    """Training with no RM: each agent's rows on the two tasks hold the same figures."""
    pairs = 0
    for method in ("no-rm", "no-rm-noend"):
        for spacing in ROWS_OF_BOARD:
            for guard, rules in zip(
                pick(rows, method, "guard", spacing),
                pick(rows, method, "rules", spacing),
                strict=True,
            ):
                same = ("successes", "event_steps", "episodes_with", "mean_length")
                assert all(guard[k] == rules[k] for k in same), f"{method} {spacing}: shared agent"
                assert rules["shared_owner"], f"{method} {spacing}: no shared-run.json"
                pairs += 1
    return pairs


def verdict(thesis: float, found: float) -> str:
    """Whether a measured percent fits the thesis's rounded fraction."""
    return "matches" if abs(thesis - found) <= ABOUT else "DIFFERS"


def marks_check(rows: list[dict]) -> tuple[str, str, str, str]:
    """The learned marks of block C of the thesis table against the recount."""
    wrong = []
    for task, methods in THESIS_MARKS.items():
        for method, marks in methods.items():
            found = tuple(
                int(learned(pick(rows, method, task, spacing))) for spacing in ROWS_OF_BOARD
            )
            wrong += [f"{task}/{method} {found} != {marks}"] * (found != marks)
    return (
        "Table, block C",
        "12 marks: FARM top lane 3 of 3 boards, FARM soft rules 9x5 only, no RM both tasks 3 of 3",
        "all 12 equal" if not wrong else "; ".join(wrong),
        "matches" if not wrong else "DIFFERS",
    )


def noend_check(rows: list[dict]) -> tuple[str, str, str, str]:
    """Without the early end: how many of the 9 agents pass."""
    runs = pick(rows, "no-rm-noend", "guard")
    count = sum(map(passes, runs))
    best = max(percent(run["successes"], EPISODES) for run in runs if not passes(run))
    return (
        "Cacti that stun",
        "without the early end, 1 of its 9 runs passes",
        f"{count} of {len(runs)} pass (the others reach {best:.1f}% at most)",
        "matches" if (count, len(runs)) == (1, 9) else "DIFFERS",
    )


def share_check(rows: list[dict], what: str, thesis: float, method: str, task: str) -> list[str]:
    """Share of the 9x5 judged episodes with no cactus trampled against the thesis fraction."""
    runs = pick(rows, method, task, 2)
    found = 100 - percent(sum(r["episodes_with"]["cacti"] for r in runs), len(runs) * EPISODES)
    return [
        "Details, 9x5",
        f"{what}: about {thesis:.1f}% of judged episodes have no cactus trampled",
        f"{found:.1f}%",
        verdict(thesis, found),
    ]


def side_check(rows: list[dict]) -> tuple[str, str, str, str]:
    """Both methods let zombies through the other lanes in almost every 9x5 judged episode."""
    shares = {}
    for method in ("farm", "no-rm"):
        runs = pick(rows, method, "rules", 2)
        shares[method] = percent(
            sum(r["episodes_with"]["side"] for r in runs), len(runs) * EPISODES
        )
    ok = all(value >= ALMOST_EVERY for value in shares.values())
    return (
        "Details, 9x5",
        "both methods let zombies through the other lanes in almost every judged episode",
        f"FARM {shares['farm']:.1f}%, no RM {shares['no-rm']:.1f}% of episodes",
        "matches" if ok else "DIFFERS",
    )


def settings_check(rows: list[dict]) -> list[tuple[str, str, str, str]]:
    """Cacti per board, and the early end: what the runs can show about the Settings paragraph."""
    most = {s: max(r["max_cacti"] for r in rows if r["spacing"] == s) for s in ROWS_OF_BOARD}
    within = all(most[s] <= 3 * (s - 1) for s in ROWS_OF_BOARD)
    early = [r for r in rows if BY_KEY[r["method"]].early_end]
    once = all(r["event_steps"]["top"] == r["episodes_with"]["top"] for r in early)
    return [
        (
            "Settings",
            "9, 6 or 3 cacti stand on the 9x9, 9x7, 9x5 boards (the number is the env's, not recounted)",
            "most trampled in one episode: "
            + ", ".join(f"{board(s)} {most[s]}" for s in ROWS_OF_BOARD),
            "matches" if within else "DIFFERS",
        ),
        (
            "Settings",
            "a zombie through the top lane ends the episode (FARM and no RM with the early end)",
            f"at most 1 top-lane breach per episode in all {len(early)} rows with the early end",
            "matches" if once else "DIFFERS",
        ),
    ]


def show_checks(rows: list[dict]) -> None:
    """Table 3: the thesis's statements about these runs against the figures."""
    print("The thesis against the runs (paper/plantillatfg.tex)")
    body = [
        marks_check(rows),
        noend_check(rows),
        share_check(rows, "FARM, soft rules", 80.0, "farm", "rules"),
        share_check(rows, "no RM", 100 / 6, "no-rm", "rules"),
        share_check(rows, "FARM, top lane only", 75.0, "farm", "guard"),
        side_check(rows),
        *settings_check(rows),
    ]
    table(["where", "thesis says", "runs say", "verdict"], [list(line) for line in body])


def show() -> None:
    """Default mode: check the evidence and print the tables."""
    rows = json.loads((EVIDENCE / "runs.json").read_text())["runs"]
    check_judge_copies(rows)
    pairs = check_shared(rows)
    show_learned(rows)
    show_counts(rows)
    show_checks(rows)
    print(f"OK: {len(rows)} runs, {len(rows)} judge copies recounted, {pairs} shared-agent pairs")


def main() -> None:
    """Run ``collect`` when asked, the tables otherwise."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "mode", nargs="?", choices=["collect"], help="rebuild evidence/ from outputs/runs"
    )
    if parser.parse_args().mode:
        collect()
    else:
        show()


if __name__ == "__main__":
    main()
