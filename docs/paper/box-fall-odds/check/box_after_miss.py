"""Replay trained box-carry agents past a missed next-move pickup (box-miss packet, 2026-11-22).

Usage, from the main checkout with ``PYTHONPATH=app``::

    python -P <FP>/tools/box_after_miss.py --out <FP>/box-miss RUN [RUN ...]

(``-P``: this folder's ``queue.py`` would shadow the standard ``queue`` that torch imports.)

``RUN`` is one seed folder of a ``train-rl`` PPO run (``config.yaml`` and ``agent.pt``). Each run
plays the judge's test episodes: its final model, greedy when the run's ``eval_greedy`` says so,
on reset seeds ``seed_base + i`` (``test-rl`` defaults: 100 episodes from 2000000), in the run's
own world. The machine no longer ends an episode where it breaks for good (a state with no path
to a final state); only the environment does. A run with a machine plays two modes:

- ``forgive``: a step into such a state leaves the machine in the state it had before the step,
  so the agent keeps seeing that state and the machine keeps running from it;
- ``dead``: the machine enters the state, and the episode goes on with that state's input.

A run without a machine (no-RM) plays its own episodes (``own``). A fall is a ``box_fell`` step;
the next move can pick the box up when, right after the fall, the box lies in the cell the agent
faces. Writes ``<out>/replay.json`` (every episode) and ``<out>/replay.md`` (tables with 95%
Wilson score intervals, per seed and pooled per arm, world and mode). Each replay is checked
against the judge's own traces (``agent-traces/ep<i>.json``): the actions must agree up to where
the judge's episode ended, or up to the first break in ``forgive`` mode.
"""

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import Any

import torch
import yaml
from minigrid.core.actions import Actions

from scripts.test_rl import CPU, run_config
from src.arm_fm import make_run_environment
from src.arm_fm.environments import RewardMachineObservation
from src.arm_fm.ppo import MODEL_FILES, load_ppo_agent
from src.arm_fm.service_room import DIRECTIONS, cells_of_type, reference_labels

FORGIVE, DEAD, OWN = "forgive", "dead", "own"
OUTCOMES = ("exit_with_box", "exit_without_box", "time_out", "machine_end")
# Side of the fallen box seen from the agent (0 front, 1 right, 2 behind, 3 left) -> the turns
# that bring it closer to the front.
TURNS_TOWARD = {1: (Actions.right,), 2: (Actions.left, Actions.right), 3: (Actions.left,)}
Z = 1.96


# ======================================================================================
#                                       ONE EPISODE
# ======================================================================================


def break_states(machine) -> frozenset[str]:
    """States with no path to a final state (the declared rejecting ones with no final)."""
    if not machine.final_states:
        return frozenset(machine.rejecting_states)
    reach = set(machine.final_states)
    grown = True
    while grown:
        sources = {t.source for t in machine.transitions if t.destination in reach}
        grown = not sources <= reach
        reach |= sources
    return frozenset(set(machine.states) - reach)


def _fall(base) -> dict[str, Any]:
    """The fall that just happened: where the box lies, seen from the agent."""
    box = tuple(int(value) for value in cells_of_type(base, "box")[0])
    offset = (box[0] - int(base.agent_pos[0]), box[1] - int(base.agent_pos[1]))
    side = (DIRECTIONS.index(offset) - int(base.agent_dir)) % 4
    return {
        "side": side,
        "possible": side == 0,
        "taken": False,
        "first_action_after": None,
        "toward": None,
    }  # a fall on the episode's last step has no move after it


def _close_fall(fall: dict[str, Any], action: int, holding: bool) -> None:
    """Record the move right after ``fall``: whether it picked the box up, and how it turned."""
    fall["taken"] = holding
    fall["first_action_after"] = action
    fall["toward"] = None if fall["possible"] else action in TURNS_TOWARD[fall["side"]]


def _later_pickups(falls: list[dict[str, Any]], labels: list[dict[str, bool]]) -> None:
    """For each missed fall, the moves from the fall to the next pickup (None: never)."""
    for fall in falls:
        fall["picked_up_after"] = None
        if fall["taken"]:
            continue
        index = fall["step"] - 1
        for later in range(index + 2, len(labels)):
            if labels[later]["holding_box"]:
                fall["picked_up_after"] = later - index
                break


def _outcome(label: dict[str, bool], truncated: bool) -> str:
    if label["at_exit"]:
        return "exit_with_box" if label["holding_box"] else "exit_without_box"
    return "time_out" if truncated else "machine_end"


def play_episode(run, act, seed: int, mode: str, breaks: frozenset[str]) -> dict[str, Any]:
    """One test episode on ``seed``; the machine breaks per ``mode`` without ending it."""
    env = run.env
    base = env.unwrapped
    machine_env = env.reward_machine if isinstance(env, RewardMachineObservation) else None
    observation, _ = env.reset(seed=seed)
    actions, labels, falls = [], [], []
    first_break, forgiven, waiting = None, 0, None
    done = truncated = False
    while not done:
        before = machine_env.runtime.state if machine_env else None
        action = int(act(observation))
        observation, _, terminated, truncated, info = env.step(action)
        actions.append(action)
        labels.append(reference_labels(base))
        if machine_env is not None and info["rm_state"] in breaks:
            first_break = first_break or len(actions)
            if mode == FORGIVE:  # the machine forgives: back to its state before the step
                forgiven += 1
                machine_env.runtime.state = before
                observation[env.state_key] = env.state_vectors[before]
        if waiting is not None:
            _close_fall(waiting, action, labels[-1]["holding_box"])
            waiting = None
        if labels[-1]["box_fell"]:
            waiting = {"step": len(actions), **_fall(base)}
            falls.append(waiting)
        done = bool(terminated or truncated)
    _later_pickups(falls, labels)
    first_miss = next((fall for fall in falls if not fall["taken"]), None)
    return {
        "reset_seed": seed,
        "length": len(actions),
        "outcome": _outcome(labels[-1], bool(truncated)),
        "first_break": first_break,
        "forgiven_steps": forgiven,
        "falls": falls,
        "first_miss": None if first_miss is None else falls.index(first_miss),
        "actions": actions,
    }


# ======================================================================================
#                                        ONE RUN
# ======================================================================================


def _judge_matches(directory: Path, episode: dict[str, Any], index: int, mode: str) -> bool | None:
    """Whether the replay plays the judge's actions up to where the judge's episode ended."""
    path = directory / "agent-traces" / f"ep{index}.json"
    if not path.is_file():
        return None
    judged = json.loads(path.read_text(encoding="utf-8"))
    if judged["reset_seed"] != episode["reset_seed"]:
        return False
    length = len(judged["actions"])
    if mode == FORGIVE and episode["first_break"] is not None:
        length = min(length, episode["first_break"])
    return episode["actions"][:length] == judged["actions"][:length]


def replay_run(directory: Path, episodes: int, seed_base: int) -> list[dict[str, Any]]:
    """Play the run's test episodes in every mode that applies; one result per mode."""
    saved = yaml.safe_load((directory / "config.yaml").read_text(encoding="utf-8"))
    config = run_config(saved, seed_base)
    if config.algorithm != "ppo":
        raise SystemExit(f"{directory}: only PPO runs are replayed, not {config.algorithm}")
    _, suite, card, arm, _ = directory.parent.name.split("__")
    run = make_run_environment(config)
    results = []
    try:
        agent = load_ppo_agent(directory / MODEL_FILES["final"], run, CPU)
        machine_env = getattr(run.env, "reward_machine", None)
        breaks = frozenset()
        modes = [OWN]
        if machine_env is not None:
            machine = machine_env.runtime.machine
            breaks = break_states(machine)
            machine_env.terminal_states = frozenset(machine.final_states)  # breaks never end it
            modes = [FORGIVE, DEAD]
        for mode in modes:
            # One action stream per mode, seeded like the judge's (it matters only when sampling).
            generator = torch.Generator().manual_seed(config.seed)

            def act(observation, generator=generator):
                return agent.act(observation, generator, deterministic=config.eval_greedy)

            played = [play_episode(run, act, seed_base + i, mode, breaks) for i in range(episodes)]
            matches = [_judge_matches(directory, ep, i, mode) for i, ep in enumerate(played)]
            results.append(
                {
                    "run": f"{directory.parent.name}/{directory.name}",
                    "suite": suite,
                    "card": card,
                    "arm": arm,
                    "world": config.env_kwargs.get("fall_turn", "face"),
                    "seed": config.seed,
                    "mode": mode,
                    "break_states": sorted(breaks),
                    "judge_check": {
                        "matched": matches.count(True),
                        "differ": matches.count(False),
                        "no_trace": matches.count(None),
                    },
                    "summary": summarize(played),
                    "episodes": played,
                }
            )
    finally:
        run.env.close()
    return results


# ======================================================================================
#                                        SUMMARIES
# ======================================================================================


def wilson(k: int, n: int) -> list[float] | None:
    """95% Wilson score interval of k successes in n trials; None without trials."""
    if n == 0:
        return None
    p = k / n
    denominator = 1 + Z * Z / n
    center = (p + Z * Z / (2 * n)) / denominator
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denominator
    return [max(0.0, center - half), min(1.0, center + half)]


def summarize(episodes: list[dict[str, Any]]) -> dict[str, Any]:
    """Counts and shares over episodes; the after-miss figures use each episode's first miss."""
    falls = [fall for episode in episodes for fall in episode["falls"]]
    missed = [episode for episode in episodes if episode["first_miss"] is not None]
    first = [episode["falls"][episode["first_miss"]] for episode in missed]
    forced = [fall for fall in first if not fall["possible"]]
    later = [fall["picked_up_after"] for fall in first if fall["picked_up_after"] is not None]
    outcomes = [episode["outcome"] for episode in missed]
    counts = {
        "episodes": len(episodes),
        "falls": len(falls),
        "possible": sum(fall["possible"] for fall in falls),
        "possible_taken": sum(fall["possible"] and fall["taken"] for fall in falls),
        "misses": sum(not fall["taken"] for fall in falls),
        "forced_misses": sum(not fall["taken"] and not fall["possible"] for fall in falls),
        "miss_episodes": len(missed),
        "picked_up_later": len(later),
        "median_moves_to_pickup": median(later) if later else None,
        "forced_first_misses": len(forced),
        "turned_toward_first": sum(bool(fall["toward"]) for fall in forced),
        **{f"after_miss_{name}": outcomes.count(name) for name in OUTCOMES},
        "exit_with_box_all": sum(episode["outcome"] == "exit_with_box" for episode in episodes),
    }
    shares = {
        "possible_of_falls": (counts["possible"], counts["falls"]),
        "taken_of_possible": (counts["possible_taken"], counts["possible"]),
        "picked_up_later_of_miss_episodes": (counts["picked_up_later"], len(missed)),
        "turned_toward_of_forced_first_misses": (counts["turned_toward_first"], len(forced)),
        **{
            f"{name}_of_miss_episodes": (counts[f"after_miss_{name}"], len(missed))
            for name in OUTCOMES
        },
        "exit_with_box_of_episodes": (counts["exit_with_box_all"], len(episodes)),
    }
    return {
        **counts,
        "shares": {
            key: {"k": k, "n": n, "share": k / n if n else None, "ci95": wilson(k, n)}
            for key, (k, n) in shares.items()
        },
    }


def pool(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One summary per arm, world and mode over every seed."""
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[row["arm"], row["world"], row["mode"]].append(row)
    return [
        {
            "arm": arm,
            "world": world,
            "mode": mode,
            "seeds": [row["seed"] for row in group],
            "summary": summarize([episode for row in group for episode in row["episodes"]]),
        }
        for (arm, world, mode), group in sorted(groups.items())
    ]


# ======================================================================================
#                                         OUTPUT
# ======================================================================================

COLUMNS = (
    "episodes",
    "falls / ep",
    "next move could pick up (of falls)",
    "picked up then (of those)",
    "misses (forced)",
    "picked up later (of miss eps)",
    "median moves to it",
    "turned toward it first (of forced first misses)",
    "exit with box (of miss eps)",
    "exit without box (of miss eps)",
    "time out (of miss eps)",
    "exit with box (all eps)",
)


def _cell(share: dict[str, Any]) -> str:
    if not share["n"]:
        return "-"
    low, high = share["ci95"]
    return f"{share['k']}/{share['n']} = {100 * share['share']:.1f}% [{100 * low:.1f}, {100 * high:.1f}]"


def _cells(summary: dict[str, Any]) -> list[str]:
    shares = summary["shares"]
    steps = summary["median_moves_to_pickup"]
    per_episode = summary["falls"] / summary["episodes"] if summary["episodes"] else 0.0
    return [
        str(summary["episodes"]),
        f"{per_episode:.2f}",
        _cell(shares["possible_of_falls"]),
        _cell(shares["taken_of_possible"]),
        f"{summary['misses']} ({summary['forced_misses']})",
        _cell(shares["picked_up_later_of_miss_episodes"]),
        "-" if steps is None else f"{steps:g}",
        _cell(shares["turned_toward_of_forced_first_misses"]),
        _cell(shares["exit_with_box_of_miss_episodes"]),
        _cell(shares["exit_without_box_of_miss_episodes"]),
        _cell(shares["time_out_of_miss_episodes"]),
        _cell(shares["exit_with_box_of_episodes"]),
    ]


def _table(keys: list[str], rows: list[tuple[list[str], dict[str, Any]]]) -> list[str]:
    head = [*keys, *COLUMNS]
    lines = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    lines += ["| " + " | ".join([*key, *_cells(summary)]) + " |" for key, summary in rows]
    return lines


def write_markdown(path: Path, rows: list[dict[str, Any]], pooled: list[dict[str, Any]]) -> None:
    checks = [
        f"- `{row['run']}` {row['mode']}: breaks at {row['break_states'] or 'none'}; judge "
        f"traces matched {row['judge_check']['matched']}, differ {row['judge_check']['differ']}, "
        f"missing {row['judge_check']['no_trace']}"
        for row in rows
    ]
    pooled_rows = [([p["arm"], p["world"], p["mode"]], p["summary"]) for p in pooled]
    seed_rows = [
        ([row["arm"], row["world"], row["mode"], str(row["seed"])], row["summary"])
        for row in sorted(rows, key=lambda r: (r["arm"], r["world"], r["mode"], r["seed"]))
    ]
    lines = [
        "# Box carry: what the agent does after a missed next-move pickup",
        "",
        "Made by `tools/box_after_miss.py` (docstring: modes, seeds, definitions). Cells read "
        "`k/n = share [95% Wilson CI]`. A miss is a fall whose next move did not pick the box up; "
        "forced: the box was not in front of the agent right after the fall. The after-miss "
        "columns use each episode's first miss.",
        "",
        "## Pooled per arm, world and mode",
        "",
        *_table(["arm", "world", "mode"], pooled_rows),
        "",
        "## Per seed",
        "",
        *_table(["arm", "world", "mode", "seed"], seed_rows),
        "",
        "## Checks against the judge's traces",
        "",
        *checks,
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, type=Path, help="Folder for replay.json and .md")
    parser.add_argument("--episodes", type=int, default=100, help="Test episodes per run")
    parser.add_argument("--seed-base", type=int, default=2_000_000, help="First reset seed")
    parser.add_argument("runs", nargs="+", type=Path, help="Seed folders of train-rl runs")
    args = parser.parse_args()

    rows = [
        row for folder in args.runs for row in replay_run(folder, args.episodes, args.seed_base)
    ]
    pooled = pool(rows)
    args.out.mkdir(parents=True, exist_ok=True)
    settings = {"episodes": args.episodes, "seed_base": args.seed_base, "model": "final"}
    (args.out / "replay.json").write_text(
        json.dumps({"settings": settings, "pooled": pooled, "runs": rows}, indent=1) + "\n",
        encoding="utf-8",
    )
    write_markdown(args.out / "replay.md", rows, pooled)
    for item in pooled:
        print(item["arm"], item["world"], item["mode"], " | ".join(_cells(item["summary"])))


if __name__ == "__main__":
    main()
