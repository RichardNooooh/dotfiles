# OpenCode Environment

OpenCode-specific operational rules loaded alongside the shared global `AGENTS.md`.

## Shell

- OpenCode executes tool commands with `/usr/bin/bash`.

## Delegation

- Load `bounded-delegation` before delegating to subagents and follow its primary review gates.
- Quote `consult` verbatim under **Consult's feedback**; put your own critique or synthesis under
  **Primary agent's take**.
- Start a fresh `consult` session after 10 prompts to one session.

## Research Delegation

- Default to a fresh `research` subagent (never resume it) for external docs, release notes, or current sources,
  including approved prior-art checks.
- Use one `research` agent by default; run up to three in parallel only for independently answerable briefs.
- Keep briefs concise: one focused question, at most two supporting goals, narrow source boundaries, and a clear
  stopping condition.
