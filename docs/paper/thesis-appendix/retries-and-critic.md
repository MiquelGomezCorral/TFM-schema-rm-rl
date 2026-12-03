- Was: Appendix C.8, "Retries and the Critic" (Implementation details). It left the thesis on 2026-12-03; the numbers of sections, tables and figures below are those of the thesis as it stood that day.
- Where its data, scripts and pages live: The loop is in [`app/src/compiler/pipeline.py`](../../../app/src/compiler/pipeline.py) and the engines in [`app/src/engines/`](../../../app/src/engines/). Evidence entries: [`docs/paper/critic-outage-retry/`](../critic-outage-retry/) and [`docs/paper/attempt-counting/`](../attempt-counting/).

# Retries and the Critic

A rejection by the Critic starts a new attempt (Section 3.5). Failures of providers and tools, and inputs too large for the Critic, follow rules of their own:

- **Generator provider**: a passing failure of the Generator's provider, such as a timeout or a rate limit, uses no attempt. The same attempt is rerun, up to ten times in a row.
- **Invalid Generator answer**: it uses an attempt, like a rejection.
- **Critic**: a failed Critic request, or a Critic answer that cannot be read, is repeated on the same candidate, up to ten times.
- **Limits and permanent errors**: when either limit of ten runs out, or when a provider gives a permanent error, the run ends.
- **MONA or FL-AT**: a failure of MONA, or of FL-AT's translation of the formula into MONA's input, also ends the run instead of using an attempt.
- **Large inputs**: an RM text longer than 200,000 characters reaches the Critic as a summary. A task with more than twelve propositions gets no compiler clues.
