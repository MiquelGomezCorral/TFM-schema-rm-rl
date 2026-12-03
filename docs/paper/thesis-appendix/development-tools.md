- Was: the two subsections of Appendix B.3, "Development tools" ("The task settings page" and "The RM viewer"), with their two figures. They left the thesis on 2026-12-03, which now describes both tools in one paragraph.
- Where its data, scripts and pages live: the web page is [`app/app.py`](../../../app/app.py), and the four screenshots are in [`paper/images/devprocess/`](../../../paper/images/devprocess/).

# The two tools built for the project

Besides the AI agents and the general tools (LaTeX, Python, Visual Studio Code and Orca), the work relies on two
tools built for it: the task settings page and the RM viewer. Both were developed with AI agents.

## The task settings page

A small local web page gathers the human input and the settings of a run. It is `app/app.py`, built with the
Python library Dash, and it does four things:

- **Input**: it loads the environment description in Markdown, or a task list that names an environment and its
  tasks, and takes the tasks to build.
- **Settings**: it sets the number of attempts, the thinking level and the optional steps, such as the Critic, the
  state descriptions and the local embeddings.
- **Run**: it shows the log, the warnings and the errors. At the end it shows the RM built, drawn by the viewer
  below.
- **Saved RMs**: it also loads a saved RM to view it.

![The local web page for the settings of a run](../../../paper/images/devprocess/web-ui.png)

One local web page holds the settings of a run and shows its result. It holds the Generator and Critic settings,
the environment description and the tasks, and shows the compiled RM with its state graph.

## The RM viewer

The tool that helps most is a viewer that makes RMs easier to read. It reads the text of an RM and draws it as an
interactive graph. The graph appears in the web page, or in a stand-alone HTML or SVG file made by the `render-rm`
command, and both use the same drawing code. To keep the graph readable, the viewer compacts the RM in three ways:

- **One arrow per pair of states**: all transitions between the same two states share one arrow. Its label gives
  how many transitions it holds and their reward, or *mixed* when the rewards differ. Its colour tells whether it
  costs, gains or does neither, as in the drawings of the thesis.
- **Propositions on demand**: the guards stay off the graph. Clicking an arrow opens a panel that lists each
  transition it holds, with its reward and its guard, the guard split into one chip per proposition.
- **A fixed layout**: the graph runs from the start at the top to the final state at the bottom. The well gets a
  lane of its own on the left, and states move off the arrows they are not part of.

Hovering an arrow highlights it, and hovering a state highlights the arrows that leave it. Unlike the drawings of
the thesis, the viewer also draws the implicit stay of each state, the step that matches none of its transitions,
as a loop labelled `else` with reward 0.

![An RM with one arrow per pair of states, each labelled with its number of transitions and its reward](../../../paper/images/devprocess/rm-viewer-1.png)

![The panel of a clicked arrow: each transition with its guard and reward](../../../paper/images/devprocess/rm-viewer-2.png)

![A hovered state, with the arrows that leave it highlighted](../../../paper/images/devprocess/rm-viewer-3.png)
