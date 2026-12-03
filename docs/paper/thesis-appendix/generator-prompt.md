- Was: Appendix C.5, "The Generator prompt" (Implementation details). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The prompt files are in [`app/src/prompts/compiler-rm/`](../../../app/src/prompts/compiler-rm/) (`declare-templates.md`, `generator-clauses.system.md`, `generator-clauses.user.md`). Evidence entries: [`docs/paper/generator-prompt-loop/`](../generator-prompt-loop/), [`docs/paper/hidden-output-schema/`](../hidden-output-schema/), [`docs/paper/until-prompt-fix/`](../until-prompt-fix/) and [`docs/paper/stated-order-rule/`](../stated-order-rule/).

# The Generator prompt

The prompt of the Generator has three parts: a system prompt, a user prompt and a catalogue of the Declare templates. The catalogue gives, for each template, its arguments, its kind (goal or rule), its meaning in English and its LTLf formula in IBM's syntax. It states that only Existence and ExistenceTwo are goals and that every rule holds when nothing happens. Beside the catalogue, a second table maps thirteen typical phrases to templates.

The model is a general-purpose one, so it needs instructions to know what job it has to do. The system prompt gives the general ones, that is, what the work is, how to do it, what the model receives on each run and some worked examples. The user prompt is specific to a single run. It carries the task, the environment description in Markdown and, on a retry, the comments of the Critic. The propositions come from the environment description, so the same prompt serves any environment.

The instructions for the priority list the preference cues that make a clause soft: "if possible", "preferably", "ideally", "try to", "when you can", "it would be nice" and, for a ban, "try not to". Every other clause is hard. A cue covers the step it qualifies, not the order word that leads into that step.

A rule holds while nothing happens, so without a goal nothing makes the agent take a step. A step the task asks for is **lone** when no hard order puts it before a later step that must happen, that is, when no hard Precedence chain links it to a later step that has a hard Existence. Every lone step gets its own hard Existence, and no other step does. Three kinds of step are lone:

- A step asked for on its own;
- The last hard step of an order;
- A step whose later step is only preferred, since a soft Existence forces nothing.

An order is written as a hard Existence of its last step and one Precedence for each pair of consecutive steps. The *sequence* example is built this way: Existence(`at_goal`), Precedence(`has_key`, `door_open`) and Precedence(`door_open`, `at_goal`), with no Precedence(`has_key`, `at_goal`) (Table 3.2).

When the task states an order, the order stays as a Precedence even if the environment already forces it, so the RM follows the instruction and not one layout of the environment. When the task states no order, none is added.
