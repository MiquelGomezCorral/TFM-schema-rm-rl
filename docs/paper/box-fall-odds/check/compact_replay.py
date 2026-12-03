"""Shrink a ``box_after_miss.py`` replay.json to what ``box_fall_odds.py`` reads.

Drops each episode's ``actions`` list, the ``pooled`` tables (they follow from the runs) and the
``forgive`` runs (the thesis reports ``dead`` and ``own``), so every file stays under the 1 MB
limit of the repository's pre-commit hook.

Usage: python docs/paper/box-fall-odds/check/compact_replay.py REPLAY_JSON OUT_JSON
"""

import json
import sys
from pathlib import Path


def compact(replay: dict) -> dict:
    """The replay without ``actions``, ``pooled`` and the ``forgive`` runs."""
    runs = [run for run in replay["runs"] if run["mode"] != "forgive"]
    for run in runs:
        for episode in run["episodes"]:
            del episode["actions"]
    return {"settings": replay["settings"], "runs": runs}


if __name__ == "__main__":
    source, target = Path(sys.argv[1]), Path(sys.argv[2])
    replay = json.loads(source.read_text(encoding="utf-8"))
    target.write_text(json.dumps(compact(replay), separators=(",", ":")) + "\n", encoding="utf-8")
