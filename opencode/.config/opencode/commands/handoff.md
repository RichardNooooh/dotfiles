---
description: Compact the current conversation into a handoff document for another agent to pick up.
---

Write a self-contained handoff summarizing this session for a fresh agent and save it under `/tmp/opencode/` (not the workspace).

Include:

- Goal, success criteria, current state, and the next concrete step.
- Confirmed decisions (with rationale) separated from assumptions and open questions needing approval.
- What was tried and verified, what must not be redone, and active blockers.
- **User preferences:** standing preferences and corrections still in force (with scope/exceptions; link instruction files instead of duplicating them).
- **Suggested skills:** skills the next agent should invoke.
- **Previous handoffs:** absolute-path Markdown links to handoff files this session used directly (omit if none; do not copy older chains).

Reference specs, plans, ADRs, issues, commits, and diffs by path or URL instead of duplicating them. Redact all secrets and PII.
