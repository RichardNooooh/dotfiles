---
description: Compact the current conversation into a handoff document for another agent to pick up.
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save it under `/tmp/opencode/`, not the current workspace.

Assume this is the last turn of the current session. Write for a fresh agent that can read the handoff and its linked artifacts, but cannot see this conversation. Capture the user's goal and success criteria, constraints, decisions and their rationale, current state, what was tried and verified, blockers, and the next concrete step. Preserve any relevant corrections or commitments that aren't recorded elsewhere.

Before saving, review the user's explicit preferences and corrections, including those carried forward from earlier handoffs. Record the ones still in force in a **User preferences** section as instructions the next agent can follow. Preserve their scope and exceptions; don't turn a one-off decision into a standing preference. If a preference is already recorded in an instruction file, link to it.

Separate confirmed decisions from assumptions and questions that still need the user's input. Before saving, check that the next agent can tell what to do, what not to redo, and where it needs approval without reopening this session.

Include a "suggested skills" section in the document, which suggests skills that the agent should invoke.

If this session picked up from one or more handoff files, include a "Previous handoffs" section with a Markdown link using the absolute path of each file this session used directly. Let those files link to their own predecessors rather than copying the full chain. Omit the section if there is no known predecessor. Keep the new handoff self-contained for the next step; use the links to trace earlier decisions and context.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.
