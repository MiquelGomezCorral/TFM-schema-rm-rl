r"""The appendix "IBM template examples" as a catalogue of eight blocks, one per template.

A block shows the template with its example propositions and plain sentences, its LTLf formula, its DFA and its
final RM as a hard and as a soft clause. Clause, LTLf, MONA DFA and RMs come from ``build.py`` (``compile_entry``
with its checks, so nothing is written for a machine that fails one). The DFA is MONA's automaton as
``flat_tool.compile_dfa`` returns it: its redundant first state is already removed, as in the thesis figures after
Step 2.1 (``paper/images/farm/dfa-*.tex``), and it is drawn like them. The RMs are drawn as in ``build.py``.

Writes, in ``paper/images/template-blocks/``, ``blocks.tex`` (the thesis ``\input``s it) and, per template,
``<Template>-dfa.tex``, ``<Template>-hard.tex`` and ``<Template>-soft.tex``. It touches none of ``build.py``'s
output (``paper/images/templates/``).

Run from the repository root, in RM_RL_env with MONA on PATH:
env PYTHONPATH=app:docs/paper/results-figures:docs/paper/template-machines python -P -W ignore docs/paper/template-machines/build_blocks.py
"""

from itertools import product
from pathlib import Path

from build import (
    ENTRIES,
    LAYOUT,
    SETTINGS,
    arrow_label,
    compile_entry,
    formula_tex,
    guard_cube,
    guard_tex,
    tex_proposition,
)
from draw_machines import arrow_colour

OUT = Path(__file__).resolve().parents[3] / "paper/images/template-blocks"
FOLDER = "images/template-blocks"  # as the thesis reads it, relative to paper/

# ======================================================================================
#                                    DRAWING LAYOUT
# ======================================================================================
# Positions are in cm and written by hand. {template: (positions, {"src>dst": (edge options, label options)})}.
# A DFA arrow is straight with its label on the line and a loop goes above its state; an RM arrow is straight
# with its label above (build.py's rule). A row holds two RMs of 7 cm, so none is wider than that.
DFA_LAYOUT = {
    "Existence": ({"S1": (0, 0), "S2": (3.4, 0)}, {}),
    "ExistenceTwo": (
        {"S1": (0, 0), "S2": (3.0, 0), "S3": (6.0, 0)},
        {"S1>S2": ("", "above"), "S2>S3": ("", "above")},
    ),
    "Absence": (
        {"S1": (0, 1.1), "S2": (0, -1.1), "S3": (3.6, 0)},
        {"S2>S2": ("loop left", "left")},
    ),
    "RespondedExistence": (
        {"S1": (0, 1.5), "S2": (0, -1.5), "S3": (3.4, 1.5), "S4": (3.4, -1.5)},
        {
            "S1>S4": ("", "pos=0.75"),
            "S2>S3": ("", "pos=0.75"),
            "S2>S2": ("loop left", "left"),
            "S3>S3": ("loop right", "right"),
            "S4>S4": ("loop right", "right"),
        },
    ),
    "Response": (
        {"S1": (0, 0), "S2": (4.0, 1.4), "S3": (4.0, -1.4)},
        {
            "S1>S2": ("", "above left, pos=0.5"),
            "S1>S3": ("", "below left, pos=0.5"),
            "S2>S3": ("bend left=20", "right"),
            "S3>S2": ("bend left=20", "left"),
            "S2>S2": ("loop right", "right"),
            "S3>S3": ("loop right", "right"),
        },
    ),
    "Precedence": (
        {"S1": (0, 1.5), "S2": (0, -1.5), "S3": (3.4, 1.5), "S4": (3.4, -1.5)},
        {
            "S1>S4": ("", "pos=0.75"),
            "S2>S3": ("", "pos=0.75"),
            "S2>S2": ("loop left", "left"),
            "S3>S3": ("loop right", "right"),
            "S4>S4": ("loop right", "right"),
        },
    ),
    "ChainResponse": (
        {"S1": (0, 1.6), "S2": (0, -1.6), "S3": (2.7, 0), "S4": (5.6, 0)},
        {
            "S1>S2": ("", "left"),
            "S1>S3": ("", "below left, pos=0.5"),
            "S2>S3": ("", "pos=0.5"),
            "S3>S2": ("bend left=30", "below right, pos=0.5"),
            "S2>S2": ("loop left", "left"),
        },
    ),
    # S1 and S2 stand at the two ends of the row of S5, so that no arrow crosses another; S1 to S2 goes round S4
    "NotCoExistence": (
        {"S1": (0, 0), "S5": (3.4, 0), "S2": (6.8, 0), "S3": (3.4, 1.7), "S4": (3.4, -1.7)},
        {
            "S1>S2": ("out=-70, in=-110, looseness=1.5", "pos=0.5"),
            "S1>S3": ("", "pos=0.6"),
            "S1>S4": ("", "pos=0.6"),
            "S2>S3": ("", "pos=0.44"),
            "S2>S4": ("", "pos=0.44"),
            "S4>S4": ("loop right", "right"),
            "S5>S5": ("loop, out=50, in=20, looseness=6", "right"),
        },
    ),
}
# The RMs of build.py, closer together where two of them must share a row. ExistenceTwo puts its third state below
# the second, because the label "door_open / +11" is as wide as the gap between two states of a row.
RM_LAYOUT = {
    **LAYOUT,
    "ExistenceTwo": {
        "both": (
            {"u0": (0, 0), "u1": (3.0, 0), "u2": (3.0, -1.8)},
            {"u1>u2": ("", "right")},
        )
    },
    "RespondedExistence": {
        "both": (
            {"u0": (0, 0), "u1": (5.2, 0), "u2": (2.6, -1.8)},
            {"u0>u2": ("", "below left, pos=0.5"), "u2>u1": ("", "below right, pos=0.5")},
        )
    },
    "Precedence": {
        "hard": (
            {"u0": (0, 0), "u1": (3.4, 0), "u2": (3.4, -1.8)},
            {"u0>u2": ("", "below left, pos=0.5")},
        ),
        "soft": ({"u0": (0, 0), "u1": (3.4, 0)}, {"u0>u0": ("loop below", "below")}),
    },
    "ChainResponse": {
        "hard": (
            {"u0": (0, 0), "u1": (3.1, 0), "u2": (3.1, -1.9)},
            {
                "u0>u1": ("bend left=25", "above"),
                "u1>u0": ("bend left=25", "below"),
                "u1>u2": ("", "right"),
            },
        ),
        "soft": (
            {"u0": (0, 0), "u1": (3.1, 0)},
            {"u0>u1": ("bend left=25", "above"), "u1>u0": ("bend left=25", "below")},
        ),
    },
    "NotCoExistence": {
        "hard": (
            {"u0": (0, 0), "u1": (2.6, 1.5), "u2": (2.6, -1.5), "u3": (5.2, 0)},
            {
                "u0>u1": ("", "above left, pos=0.5"),
                "u0>u2": ("", "below left, pos=0.5"),
                "u1>u3": ("", "above right, pos=0.4"),
                "u2>u3": ("", "below right, pos=0.4"),
            },
        ),
        # the outer states sit further right, which leaves the loop of u0 room above it
        "soft": (
            {"u0": (0, 0), "u1": (4.6, 1.9), "u2": (4.6, -1.9)},
            {
                "u0>u1": ("bend left=12", "above left, pos=0.6"),
                "u1>u0": ("bend left=12", "below right, pos=0.5"),
                "u0>u2": ("bend right=12", "below left, pos=0.6"),
                "u2>u0": ("bend right=12", "above right, pos=0.5"),
                "u0>u0": ("loop above", "above"),
            },
        ),
    },
}
# The frame of each drawing, (left, right, low, high) in cm: the extent of its ink plus 0.05 cm, measured on the
# rendered pictures (ghostscript ``-sDEVICE=bbox``) because TikZ counts the control points of loops and bends. A
# template's hard and soft RM share one frame, so that their states line up and their captions share a line. A
# layout change needs new numbers; ink outside its frame overlaps its neighbour.
DFA_FRAMES = {
    "Existence": (-1.05, 3.95, -0.55, 1.3),
    "ExistenceTwo": (-1.05, 6.55, -0.55, 1.3),
    "Absence": (-2.6, 4.15, -1.65, 1.65),
    "RespondedExistence": (-2.9, 5.75, -2.05, 2.05),
    "Response": (-1.05, 6.7, -1.95, 1.95),
    "Precedence": (-2.9, 4.75, -2.05, 2.05),
    "ChainResponse": (-2.45, 6.15, -2.15, 2.15),
    "NotCoExistence": (-1.05, 7.6, -3.45, 3.05),
}
RM_FRAMES = {
    "Existence": (-1.0, 3.85, -0.45, 0.45),
    "ExistenceTwo": (-1.0, 5.25, -2.25, 0.45),
    "Absence": (-1.05, 3.85, -0.45, 1.15),
    "RespondedExistence": (-1.0, 5.75, -2.25, 0.45),
    "Response": (-1.0, 3.85, -0.9, 1.2),
    "Precedence": (-1.05, 3.85, -2.25, 0.45),
    "ChainResponse": (-1.0, 5.65, -2.35, 0.85),
    "NotCoExistence": (-1.0, 5.85, -2.35, 2.35),
}


# ======================================================================================
#                                    DRAWING PRIMITIVES
# ======================================================================================
def picture_tex(style, frame, lines):
    """One ``tikzpicture`` whose bounding box is ``frame``, (left, right, low, high) in cm."""
    left, right, low, high = frame
    box = f"\\path[use as bounding box] ({left},{low}) rectangle ({right},{high});"
    return "\n".join([f"\\begin{{tikzpicture}}[{style}]", box, *lines, "\\end{tikzpicture}"]) + "\n"


def node_tex(state, position, options):
    x, y = position
    return f"\\node[{', '.join(options)}] ({state}) at ({x:.2f},{y:.2f}) {{{state}}};"


def edge_tex(source, target, shape, colour, label):
    """One arrow with its label; ``shape`` is (edge options, label options), ``colour`` None for a DFA."""
    route, place = shape
    ink = f", text={colour}" if colour else ""
    node = f"node[{place}, align=center, font=\\scriptsize, fill=white, inner sep=1pt{ink}] {{{label}}}"
    arrow = f"->, {colour}" if colour else "->"
    return f"\\path[{arrow}] ({source}) edge[{route}] {node} ({target});"


# ======================================================================================
#                                          DFA
# ======================================================================================
def prime_cubes(guards, alphabet):
    """The fewest literal sets that say what the guards of one DFA arrow say together.

    MONA writes one guard per valuation it separates; ``!door_open&has_key`` and ``door_open&has_key`` read
    ``has_key``. Prime implicants are enough for the two propositions of a template.
    """
    names = sorted(alphabet)
    valuations = list(product((False, True), repeat=len(names)))
    holds = {
        values for guard in guards for values in valuations if _satisfies(guard, names, values)
    }
    cubes = [
        {name: value for name, value in zip(names, choice, strict=True) if value is not None}
        for choice in product((None, False, True), repeat=len(names))
    ]
    implicants = [cube for cube in cubes if _covered(cube, names, valuations) <= holds]
    primes = [c for c in implicants if not any(o.items() < c.items() for o in implicants)]
    return sorted(primes, key=lambda cube: (len(cube), sorted(cube.items())))


def _satisfies(guard, names, values):
    cube = guard_cube(guard) if guard else {}
    return all(values[names.index(name)] == value for name, value in cube.items())


def _covered(cube, names, valuations):
    return {
        values for values in valuations if all(values[names.index(n)] == v for n, v in cube.items())
    }


def dfa_label(guards, alphabet):
    """The label of a DFA arrow: its prime cubes, one literal per line, joined by or."""
    cubes = prime_cubes(guards, alphabet)
    return " $\\lor$ \\\\ ".join(guard_tex(cube) for cube in cubes)


def dfa_tex(name, dfa):
    positions, shapes = DFA_LAYOUT[name]
    lines = []
    for state in sorted(dfa["states"]):
        options = ["state"]
        if state == dfa["initial_state"]:
            options.append("initial")
        if state in dfa["accepting_states"]:
            options.append("accepting")
        lines.append(node_tex(state, positions[state], options))
    pairs = {}
    for (source, guard), target in sorted(dfa["transitions"].items()):
        pairs.setdefault((source, target), []).append(guard)
    for (source, target), guards in pairs.items():
        default = ("loop above", "above") if source == target else ("", "pos=0.5")
        shape = shapes.get(f"{source}>{target}", default)
        lines.append(edge_tex(source, target, shape, None, dfa_label(guards, dfa["alphabet"])))
    return picture_tex("farm graph", DFA_FRAMES[name], lines)


# ======================================================================================
#                                          RM
# ======================================================================================
def rm_tex(name, setting, paper):
    """One RM as ``build.machine_tex`` draws it, without its Hard/Soft title."""
    options = RM_LAYOUT[name]
    positions, shapes = options.get(setting) or options["both"]
    lines = []
    for state in paper.states:
        node = ["state"]
        if state == paper.initial_state:
            node.append("initial")
        if state in paper.final_states:
            node.append("accepting")
        if state in paper.rejecting_states:
            node.append("fill=gray!30")
        lines.append(node_tex(state, positions[state], node))
    pairs = {}
    for transition in paper.transitions:
        pairs.setdefault((transition.source, transition.destination), []).append(
            (transition.condition, transition.reward)
        )
    for (source, target), pay in pairs.items():
        shape = shapes.get(f"{source}>{target}", ("", "above"))
        colour = arrow_colour([reward for _, reward in pay])
        lines.append(edge_tex(source, target, shape, colour, arrow_label(pay)))
    style = "farm graph, every state/.style={minimum size=7mm, inner sep=1pt}, thick"
    return picture_tex(style, RM_FRAMES[name], lines)


# ======================================================================================
#                                         BLOCKS
# ======================================================================================
DFA_COLUMN, SENTENCE_COLUMN, RM_COLUMN = "0.58", "0.37", "0.47"  # of the line width


def captioned(width, picture, label, align="c"):
    """A drawing of a row with its short label under it, as one minipage."""
    return (
        f"\\begin{{minipage}}[{align}]{{{width}\\linewidth}}\\centering\n"
        f"\\input{{{FOLDER}/{picture}.tex}}\\par\\vspace{{3pt}}\n{label}\n\\end{{minipage}}"
    )


def block_tex(entry):
    clause = (
        f"\\textbf{{\\tmpl{{{entry.name}}}}}("
        + ", ".join(map(tex_proposition, entry.propositions))
        + ")"
    )
    sentences = (
        f"\\begin{{minipage}}[c]{{{SENTENCE_COLUMN}\\linewidth}}\\small\\raggedright\n"
        f"\\textbf{{Hard:}} ``{entry.hard_task}''\\par\\smallskip\n"
        f"\\textbf{{Soft:}} ``{entry.soft_task}''\n\\end{{minipage}}"
    )
    first = captioned(DFA_COLUMN, f"{entry.name}-dfa", "\\small DFA") + "\\hfill\n" + sentences
    second = (
        captioned(RM_COLUMN, f"{entry.name}-hard", "\\small Hard RM", "t")
        + "\\hfill\n"
        + captioned(RM_COLUMN, f"{entry.name}-soft", "\\small Soft RM", "t")
    )
    return (
        "\\noindent\\begin{minipage}{\\linewidth}\n"
        f"\\noindent {clause} \\quad ${formula_tex(entry)}$\\par\\nobreak\\vspace{{2pt}}\n"
        "{\\color{black!35}\\hrule height 0.4pt}\\vspace{6pt}\n"
        f"{first}\\par\\medskip\n{second}\n"
        "\\end{minipage}\\par\\bigskip\n"
    )


def main():
    compiled = {
        entry.name: compile_entry(entry) for entry in ENTRIES
    }  # raises before anything is written
    OUT.mkdir(parents=True, exist_ok=True)
    for entry in ENTRIES:
        _, dfa, machines = compiled[entry.name]
        (OUT / f"{entry.name}-dfa.tex").write_text(dfa_tex(entry.name, dfa))
        for setting in SETTINGS:
            _, paper = machines[setting]
            (OUT / f"{entry.name}-{setting}.tex").write_text(rm_tex(entry.name, setting, paper))
    header = "% Generated by docs/paper/template-machines/build_blocks.py; do not edit.\n"
    (OUT / "blocks.tex").write_text(header + "\n".join(block_tex(entry) for entry in ENTRIES))


if __name__ == "__main__":
    main()
