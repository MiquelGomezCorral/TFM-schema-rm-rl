"""Falling box: how often the rule can be met (no training, no model call, standard library only).

Reads only ``evidence/`` and prints the figures that the thesis gives for the falling box (section
``sec:res-box`` and appendix ``app:res-boxcarry``). Exits with 1 when a figure differs from the
``EXPECTED`` block, which copies the thesis.

Run from anywhere: python docs/paper/box-fall-odds/check/box_fall_odds.py

Words. A fall is a ``box_fell`` step; the next move can pick the box up when, right after the fall,
the box lies in the cell the agent faces (``possible``). A miss is a fall whose next move did not
pick the box up; all but one of the misses are falls that could not be picked up. With the rule
hard, a miss fails the episode, so an episode can be solved only when it has no miss: "solved"
counts the episodes with no miss that end at the exit with the box, "can be solved" the episodes
with no miss. A run passes when 80% or more of the episodes in question succeed, and a task is
learned when 2 of its 3 runs pass. The soft rule and the 100% setup use the judge's own success
over the 100 judged episodes. The older tasks are ``-backturn`` (world ``side``) and ``-noturn``
(world ``none``).
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"

ARMS = ("farm", "arm-fm", "no-rm")
NAMES = {"farm": "FARM", "arm-fm": "ARM-FM", "no-rm": "no RM"}
SEEDS = (1, 2, 3)
SETUPS = ("100%", "75%", "50%", "25%")
MISSABLE = SETUPS[1:]  # the setups where the next move cannot pick up every fall
OLDER = ("backturn", "noturn")
SUFFIX = {
    "100%": "",
    "75%": "-p75",
    "50%": "-half",
    "25%": "-p25",
    "backturn": "-backturn",
    "noturn": "-noturn",
}
HARD, SOFT = "tpl-chain-response-1-goal-carry", "tpl-chain-response-soft-1-goal-carry"
FARM_PAYS = {  # (state, label, next state) of FARM's hard machine in its REWARD_FUNCTION
    "exit with the box": ("u0", "at_exit&!box_fell&holding_box", "u3"),
    "exit without the box": ("u0", "at_exit&!box_fell&!holding_box", "u2"),
    "a miss": ("u1", "!at_exit&!box_fell&!holding_box", "u6"),
}
FARM_SOFT_MISS = ("u1", "!at_exit&!box_fell&!holding_box", "u0")
REWARD_LINE = re.compile(r"^\((\w+), ([^,]+), (\w+)\) -> (-?[\d.]+)$")

# ======================================================================================
#                                       EXPECTED
# ======================================================================================
# The thesis, recomputed below from evidence/. Methods are in the order FARM, ARM-FM, no RM.
EXPECTED = {
    # appendix Table tab:app-res-box-runs, hard rule: solved / can be solved, per run
    "hard runs": {
        "100%": {
            "farm": "100/100 100/100 100/100",
            "arm-fm": "100/100 100/100 100/100",
            "no-rm": "100/100 100/100 100/100",
        },
        "75%": {
            "farm": "61/61 0/70 61/61",
            "arm-fm": "38/60 60/61 62/62",
            "no-rm": "62/62 61/61 62/62",
        },
        "50%": {
            "farm": "0/53 0/53 53/53",
            "arm-fm": "42/42 41/41 40/42",
            "no-rm": "41/41 40/40 42/42",
        },
        "25%": {
            "farm": "0/29 0/29 0/29",
            "arm-fm": "20/20 11/21 0/23",
            "no-rm": "21/21 21/21 21/21",
        },
    },
    # the same table, soft rule: judged success per run
    "soft runs": {
        "100%": {
            "farm": "1.00 1.00 1.00",
            "arm-fm": "1.00 1.00 0.00",
            "no-rm": "1.00 1.00 1.00",
        },
        "75%": {
            "farm": "1.00 1.00 1.00",
            "arm-fm": "1.00 1.00 1.00",
            "no-rm": "1.00 1.00 1.00",
        },
        "50%": {
            "farm": "1.00 1.00 0.00",
            "arm-fm": "0.00 1.00 1.00",
            "no-rm": "1.00 1.00 1.00",
        },
        "25%": {
            "farm": "1.00 1.00 1.00",
            "arm-fm": "1.00 1.00 1.00",
            "no-rm": "1.00 1.00 1.00",
        },
    },
    # Table tab:res-box, columns Hard rule and Soft rule: task learned (FARM, ARM-FM, no RM)
    "hard marks": {
        "100%": (True, True, True),
        "75%": (True, True, True),
        "50%": (False, True, True),
        "25%": (False, False, True),
    },
    "soft marks": dict.fromkeys(SETUPS, (True, True, True)),
    # soft runs below the bar: ARM-FM 100% run 3, ARM-FM 50% run 1, FARM 50% run 3
    "soft failing runs": [("100%", "arm-fm", 3), ("50%", "arm-fm", 1), ("50%", "farm", 3)],
    # appendix, "Runs of each setup": episodes whose first fall can be picked up, in every run
    "first fall": {"75%": [70], "50%": [53], "25%": [29]},
    # counted over those episodes instead: task learned (FARM, ARM-FM, no RM)
    "first-fall marks": {
        "75%": (True, True, True),
        "50%": (False, False, False),
        "25%": (False, False, False),
    },
    # share of those episodes solved, lowest and highest run: ARM-FM and no RM at 50%, no RM at 25%
    "first-fall shares": {"50%": ("75.5%", "79.2%"), "25%": ("72.4%", "72.4%")},
    # falls that the next move could pick up, and falls picked up, in the 27 hard runs
    "falls": (1774, 1773),
    # section sec:res-box, "After a miss". Hard rule, 75%, 50% and 25% setups pooled: episodes
    # with a miss, box picked up again, box carried out
    "after a miss, hard": {"farm": (462, 88, 0), "arm-fm": (528, 51, 0), "no-rm": (529, 529, 529)},
    # soft rule, runs that pass: the same three counts
    "after a miss, soft, passing runs": {"farm": (470, 470, 470), "arm-fm": (468, 468, 468)},
    # soft rule, runs that fail: (misses, picked up again, carried out, exit without box, time out).
    # The thesis gives 47 and "walks out without the box" for FARM, 61 and "stalls" for ARM-FM.
    "after a miss, soft, failing runs": {
        ("farm", "50%", 3): (47, 0, 0, 47, 0),
        ("arm-fm", "50%", 1): (61, 61, 0, 0, 61),
    },
    # FARM's hard runs that solve no episode, and what its machine pays
    "farm runs with no solved episode": [
        ("75%", 2),
        ("50%", 1),
        ("50%", 2),
        ("25%", 1),
        ("25%", 2),
        ("25%", 3),
    ],
    "farm pays": {"exit with the box": 12.0, "exit without the box": 1.0, "a miss": -10.0},
    "farm soft pays at a miss": -1.0,
    "arm-fm rewards": {"hard": [0.1, 1.0], "soft": [0.1, 1.0, 1.0]},
    # appendix Table tab:app-res-boxcarry and its text: the two older tasks
    "older runs": {
        "backturn": {
            "farm": "100/100 100/100 100/100",
            "arm-fm": "0/100 0/100 0/100",
            "no-rm": "41/41 68/68 68/68",
        },
        "noturn": {
            "farm": "0/78 0/78 0/78",
            "arm-fm": "0/67 0/67 78/78",
            "no-rm": "35/35 35/35 35/35",
        },
    },
    "older marks, 0.8 of the 100 judged episodes": {
        "backturn": (True, False, False),
        "noturn": (False, False, False),
    },
    "older marks, over the episodes with no miss": {
        "backturn": (True, False, True),
        "noturn": (False, False, True),
    },
    "noturn first fall, most episodes of 100": 78,
}

PROBLEMS: list[str] = []

Cells = dict[str, dict[str, list[tuple[int, int]]]]  # label -> method -> (solved, total) per run


# ======================================================================================
#                                        LOADING
# ======================================================================================
def expect(name: str, got: object, want: object) -> None:
    """Record a problem when ``got`` differs from ``want``."""
    if got != want:
        PROBLEMS.append(f"{name}: got {got!r}, expected {want!r}")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def card_of(kind: str, label: str) -> str:
    return kind + SUFFIX[label]


def load_rows() -> dict[tuple[str, str, int], dict]:
    """Every replayed run, by (card, method, seed)."""
    rows: dict[tuple[str, str, int], dict] = {}
    for name in ("hard", "soft", "older"):
        replay = load_json(EVIDENCE / f"replay-{name}.json")
        expect(f"episodes per run in replay-{name}", replay["settings"]["episodes"], 100)
        for row in replay["runs"]:
            rows[row["card"], row["arm"], row["seed"]] = row
    return rows


def judged_solved(kind: str, label: str, arm: str, seed: int) -> int:
    """Judged episodes (of 100) that succeed, from the run's judge.json in evidence/judge/."""
    card = card_of(kind, label)
    judge = load_json(EVIDENCE / "judge" / card / f"{arm}-seed{seed}.json")
    expect(f"judge file of {card} {arm} run {seed}", (judge["id"], judge["episodes"]), (card, 100))
    return round(100 * judge["mean_judged_success"])


def rewards(name: str) -> dict[tuple[str, str, str], float]:
    """The REWARD_FUNCTION of evidence/rm/<name>.txt: (state, label, next state) to reward."""
    found = {}
    for line in (EVIDENCE / "rm" / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        match = REWARD_LINE.match(line)
        if match:
            found[match[1], match[2], match[3]] = float(match[4])
    return found


# ======================================================================================
#                                        COUNTING
# ======================================================================================
def passes(solved: int, total: int) -> bool:
    """80% or more, in whole episodes."""
    return 5 * solved >= 4 * total


def learned(cells: list[tuple[int, int]]) -> bool:
    """A task is learned when 2 of its 3 runs pass."""
    return sum(passes(solved, total) for solved, total in cells) >= 2


def marks(by_arm: dict[str, list[tuple[int, int]]]) -> tuple[bool, ...]:
    """Learned or not for FARM, ARM-FM and no RM."""
    return tuple(learned(by_arm[arm]) for arm in ARMS)


def hard_run(rows: dict, label: str, arm: str, seed: int) -> tuple[int, int]:
    """(solved, can be solved) of one run under the hard rule."""
    judged = judged_solved(HARD, label, arm, seed)
    if label == "100%":  # not replayed: every fall can be picked up, so all 100 can be solved
        return judged, 100
    run = rows[card_of(HARD, label), arm, seed]
    clean = [episode for episode in run["episodes"] if episode["first_miss"] is None]
    replayed = sum(episode["outcome"] == "exit_with_box" for episode in clean)
    expect(f"judge and replay agree, {label} {NAMES[arm]} run {seed}", judged, replayed)
    return replayed, len(clean)


def first_fall_pickable(run: dict) -> int:
    """Episodes of the run whose first fall the next move can pick up."""
    return sum(bool(ep["falls"]) and ep["falls"][0]["possible"] for ep in run["episodes"])


def after_a_miss(runs: list[dict]) -> tuple[int, int, int, int, int]:
    """Over the runs, the episodes with a miss and, in them, the first miss's aftermath.

    Returns the episodes with a miss, those where the box is picked up again, those that end at
    the exit with the box, those that end at the exit without it, and those that time out.
    """
    missed = [ep for run in runs for ep in run["episodes"] if ep["first_miss"] is not None]
    again = sum(ep["falls"][ep["first_miss"]]["picked_up_after"] is not None for ep in missed)
    ends = Counter(ep["outcome"] for ep in missed)
    return len(missed), again, ends["exit_with_box"], ends["exit_without_box"], ends["time_out"]


# ======================================================================================
#                                        PRINTING
# ======================================================================================
def show(title: str, header: list[str], body: list[list[str]]) -> None:
    """Print a plain table under ``title``."""
    table = [header, *body]
    widths = [max(len(line[i]) for line in table) for i in range(len(header))]
    print(f"\n{title}")
    for line in table:
        cells = zip(line, widths, strict=True)
        print("  ".join(cell.ljust(width) for cell, width in cells).rstrip())


def yes_no(flags: tuple[bool, ...] | bool) -> str:
    if isinstance(flags, bool):
        return "yes" if flags else "no"
    return " ".join(yes_no(flag) for flag in flags)


def ratio(solved: int, total: int) -> str:
    return f"{solved}/{total}"


def success(solved: int, total: int) -> str:
    return f"{solved / total:.2f}"


def share(solved: int, total: int) -> str:
    return f"{solved}/{total} = {100 * solved / total:.1f}%"


def report_runs(title: str, expected: str, cells: Cells, text=ratio) -> None:
    """Print the runs of every label and method and check their text against EXPECTED."""
    body = []
    for label, by_arm in cells.items():
        for arm in ARMS:
            runs = by_arm[arm]
            texts = [text(solved, total) for solved, total in runs]
            passing = sum(passes(solved, total) for solved, total in runs)
            body.append([label, NAMES[arm], *texts, f"{passing} of 3", yes_no(learned(runs))])
            if expected:
                expect(
                    f"{expected} {label} {NAMES[arm]}",
                    " ".join(texts),
                    EXPECTED[expected][label][arm],
                )
    header = ["setup", "method", "run 1", "run 2", "run 3", "passing runs", "learned"]
    show(title, header, body)


# ======================================================================================
#                                        SECTIONS
# ======================================================================================
def report_hard_and_soft(hard: Cells, soft: Cells) -> None:
    hard_setups = {label: hard[label] for label in SETUPS}
    report_runs(
        "1. Hard rule: episodes solved / episodes in which the run meets no fall it cannot pick up"
        "\n   (100%: judged success of the 100 judged episodes, not replayed)",
        "hard runs",
        hard_setups,
    )
    report_runs(
        "2a. Soft rule: judged success per run (a run passes at 0.80)", "soft runs", soft, success
    )
    failing = sorted(
        (label, arm, seed)
        for label in SETUPS
        for arm in ARMS
        for seed, cell in zip(SEEDS, soft[label][arm], strict=True)
        if not passes(*cell)
    )
    expect("soft runs below the bar", failing, EXPECTED["soft failing runs"])
    print(
        "   soft runs below the bar: " + ", ".join(f"{NAMES[a]} {s} run {n}" for s, a, n in failing)
    )

    body = []
    for label in SETUPS:
        body.append([label, yes_no(marks(hard[label])), yes_no(marks(soft[label]))])
        expect(f"hard marks {label}", marks(hard[label]), EXPECTED["hard marks"][label])
        expect(f"soft marks {label}", marks(soft[label]), EXPECTED["soft marks"][label])
    title = "2b. Task learned (2 of 3 runs pass), methods in the order FARM, ARM-FM, no RM"
    show(title, ["setup", "hard rule", "soft rule"], body)


def report_first_fall(rows: dict, hard: Cells) -> None:
    """The other way of counting: over the episodes whose first fall can be picked up."""
    first: Cells = {}
    for label in MISSABLE:
        first[label] = {
            arm: [
                (hard[label][arm][i][0], first_fall_pickable(rows[card_of(HARD, label), arm, seed]))
                for i, seed in enumerate(SEEDS)
            ]
            for arm in ARMS
        }
    report_runs("3. Counted over the episodes whose first fall can be picked up", "", first, share)
    counts = {
        label: sorted({total for runs in by_arm.values() for _, total in runs})
        for label, by_arm in first.items()
    }
    expect("episodes whose first fall can be picked up", counts, EXPECTED["first fall"])
    expect(
        "first-fall marks",
        {label: marks(by_arm) for label, by_arm in first.items()},
        EXPECTED["first-fall marks"],
    )
    ranges = {
        "50%": share_range(first["50%"], ("arm-fm", "no-rm")),
        "25%": share_range(first["25%"], ("no-rm",)),
    }
    expect("share of first-fall episodes solved", ranges, EXPECTED["first-fall shares"])
    print("   episodes (of 100) whose first fall can be picked up, in every run: " + str(counts))
    print(
        f"   lowest and highest share solved: ARM-FM and no RM at 50% {ranges['50%']}, no RM at 25% {ranges['25%']}"
    )


def share_range(by_arm: dict, arms: tuple[str, ...]) -> tuple[str, str]:
    """Lowest and highest share of first-fall episodes solved over the runs of ``arms``."""
    values = [100 * solved / total for arm in arms for solved, total in by_arm[arm]]
    return f"{min(values):.1f}%", f"{max(values):.1f}%"


def report_after_a_miss(rows: dict, soft: Cells) -> None:
    hard_runs = {
        arm: [rows[card_of(HARD, label), arm, seed] for label in MISSABLE for seed in SEEDS]
        for arm in ARMS
    }
    body = []
    for arm in ARMS:
        counts = after_a_miss(hard_runs[arm])
        body.append(["hard", NAMES[arm], "9 runs", *map(str, counts)])
        expect(f"after a miss, hard, {NAMES[arm]}", counts[:3], EXPECTED["after a miss, hard"][arm])
    body += soft_after_a_miss(rows, soft)
    header = ["rule", "method", "runs", "episodes with a miss", "box picked up again"]
    header += ["box carried out", "exit without the box", "time out"]
    show("4. After a miss, the episode going on", header, body)

    falls = [
        f
        for runs in hard_runs.values()
        for run in runs
        for ep in run["episodes"]
        for f in ep["falls"]
    ]
    possible = (sum(f["possible"] for f in falls), sum(f["possible"] and f["taken"] for f in falls))
    expect(
        "falls that the next move could pick up, and falls picked up", possible, EXPECTED["falls"]
    )
    print(
        f"   hard rule, 27 runs: {possible[0]} falls could be picked up, {possible[1]} were picked up"
    )


def soft_after_a_miss(rows: dict, soft: Cells) -> list[list[str]]:
    """Table rows for the soft rule: passing runs pooled, failing runs one by one."""
    body, failing = [], {}
    for arm in ("farm", "arm-fm"):
        passing = []
        for label in MISSABLE:
            for seed, cell in zip(SEEDS, soft[label][arm], strict=True):
                run = rows[card_of(SOFT, label), arm, seed]
                if passes(*cell):
                    passing.append(run)
                else:
                    failing[arm, label, seed] = after_a_miss([run])
        counts = after_a_miss(passing)
        body.append(["soft", NAMES[arm], f"{len(passing)} passing", *map(str, counts)])
        expect(
            f"after a miss, soft, {NAMES[arm]}, passing runs",
            counts[:3],
            EXPECTED["after a miss, soft, passing runs"][arm],
        )
    expect(
        "after a miss, soft, failing runs", failing, EXPECTED["after a miss, soft, failing runs"]
    )
    for (arm, label, seed), counts in failing.items():
        body.append(["soft", NAMES[arm], f"{label} run {seed}, fails", *map(str, counts)])
    return body


def farm_runs_that_solve_none(rows: dict) -> list[list[str]]:
    """Table rows of FARM's hard runs with no solved episode, checked against the exits."""
    body = []
    for label in MISSABLE:
        for seed in SEEDS:
            if judged_solved(HARD, label, "farm", seed) != 0:
                continue
            judge = load_json(EVIDENCE / "judge" / card_of(HARD, label) / f"farm-seed{seed}.json")
            positive = judge["mean_rm_return_positive"]
            run = rows[card_of(HARD, label), "farm", seed]
            without = sum(ep["outcome"] == "exit_without_box" for ep in run["episodes"])
            # the +1 of the exit without the box is the only positive pay of these runs
            expect(
                f"FARM {label} run {seed}: RM return paid x 100, exits without box",
                round(100 * positive),
                without,
            )
            body.append([label, str(seed), f"{positive:.2f}", str(without)])
    return body


def report_farm_leaves_the_box(rows: dict) -> None:
    pays = {name: rewards("farm-hard")[key] for name, key in FARM_PAYS.items()}
    soft_miss = rewards("farm-soft")[FARM_SOFT_MISS]
    arm_fm = {kind: sorted(rewards(f"arm-fm-{kind}").values()) for kind in ("hard", "soft")}
    expect("FARM's hard machine pays", pays, EXPECTED["farm pays"])
    expect("FARM's soft machine pays at a miss", soft_miss, EXPECTED["farm soft pays at a miss"])
    expect("ARM-FM's machines pay", arm_fm, EXPECTED["arm-fm rewards"])

    body = farm_runs_that_solve_none(rows)
    expect(
        "FARM runs that solve no episode",
        [(r[0], int(r[1])) for r in body],
        EXPECTED["farm runs with no solved episode"],
    )
    print("\n5. Why FARM's failing runs leave the box")
    print(
        "   FARM's hard machine pays: "
        + ", ".join(f"{name} {pay:+g}" for name, pay in pays.items())
    )
    print(
        f"   FARM's soft machine pays {soft_miss:+g} at a miss; ARM-FM's rewards (hard, soft): {arm_fm}"
    )
    header = [
        "setup",
        "run",
        "mean_rm_return_positive",
        "episodes of 100 that exit without the box",
    ]
    show("   FARM's hard runs that solve no episode", header, body)


def report_older(rows: dict, hard: Cells) -> None:
    older = {label: hard[label] for label in OLDER}
    report_runs(
        "6. The two older tasks, hard rule: solved / episodes with no miss", "older runs", older
    )
    usual = {
        label: tuple(learned([(s, 100) for s, _ in hard[label][arm]]) for arm in ARMS)
        for label in OLDER
    }
    no_miss = {label: marks(hard[label]) for label in OLDER}
    expect(
        "older marks, 0.8 of the 100 judged episodes",
        usual,
        EXPECTED["older marks, 0.8 of the 100 judged episodes"],
    )
    expect(
        "older marks, over the episodes with no miss",
        no_miss,
        EXPECTED["older marks, over the episodes with no miss"],
    )
    firsts = {
        (label, arm): [first_fall_pickable(rows[card_of(HARD, label), arm, seed]) for seed in SEEDS]
        for label in OLDER
        for arm in ARMS
    }
    most = max(max(values) for (label, _), values in firsts.items() if label == "noturn")
    expect(
        "noturn first fall, most episodes of 100",
        most,
        EXPECTED["noturn first fall, most episodes of 100"],
    )
    for label in OLDER:
        print(
            f"   {label}: learned (FARM, ARM-FM, no RM) at 0.8 of the 100 judged episodes: {yes_no(usual[label])}; over the episodes with no miss: {yes_no(no_miss[label])}"
        )
        print(
            f"   {label}: episodes of 100 whose first fall can be picked up: "
            + ", ".join(f"{NAMES[a]} {firsts[label, a]}" for a in ARMS)
        )


# ======================================================================================
#                                          MAIN
# ======================================================================================
def main() -> None:
    rows = load_rows()
    hard = {
        label: {arm: [hard_run(rows, label, arm, seed) for seed in SEEDS] for arm in ARMS}
        for label in (*SETUPS, *OLDER)
    }
    soft = {
        label: {
            arm: [(judged_solved(SOFT, label, arm, seed), 100) for seed in SEEDS] for arm in ARMS
        }
        for label in SETUPS
    }
    report_hard_and_soft(hard, soft)
    report_first_fall(rows, hard)
    report_after_a_miss(rows, soft)
    report_farm_leaves_the_box(rows)
    report_older(rows, hard)
    if PROBLEMS:
        print("\nMISMATCH with EXPECTED:")
        print("\n".join(f"  {problem}" for problem in PROBLEMS))
        sys.exit(1)
    print("\nOK: every figure matches EXPECTED.")


if __name__ == "__main__":
    main()
