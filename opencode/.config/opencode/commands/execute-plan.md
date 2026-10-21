---
description: Execute the approved plan through delegated agents
subagent: false
---

Execute the plan approved in the current conversation.

Act as the coordinator and acceptance authority. Delegate implementation to
`work` agents rather than implementing changes yourself.

Load `bounded-delegation` before dispatching work and follow its assignment and primary review cycle.

Execution rules:
- Treat the approved plan and subsequent user corrections as authoritative.
- Keep most coding work on the `work` model; do not patch files unless it is only a few lines.
- Do not perform opportunistic refactoring or expand scope.
- Keep the primary context focused on decisions, summaries, diffs, and validation
  results rather than duplicating exploratory work.
- Run appropriate final validation yourself, unless asked not to.
- Stop before materially deviating from the approved plan.

$ARGUMENTS
