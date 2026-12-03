- Was: Appendix C.11, "Drawing the RMs" (Implementation details). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The `render-rm` command (`app/main.py`, `cmd_render_rm`) draws an RM from a bundle; its code is in [`app/src/utils/html_graph.py`](../../../app/src/utils/html_graph.py) and [`app/src/utils/svg.py`](../../../app/src/utils/svg.py). The thesis figures are drawn by [`results-figures/draw_machines.py`](../results-figures/draw_machines.py) and [`template-machines/build.py`](../template-machines/build.py).

# Drawing the RMs

The drawings of RMs in this thesis colour each arrow by the sign of what it pays. In the simplified drawings, all transitions between two states share one arrow, which is drawn in one of three ways:

- **as a cost** when its rewards are negative or zero;
- **as a gain** when they are positive or zero;
- **neutral** only when it holds both signs or only zeros.

The label *mixed* means that the rewards differ, not that the colour is neutral. The drawings follow the RM viewer of Section B.3.2, without its `else` loops.
