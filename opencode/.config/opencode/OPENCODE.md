# OpenCode Environment

OpenCode-specific operational rules loaded alongside the shared global `AGENTS.md`.

## Shell

- OpenCode executes tool commands with `/usr/bin/bash`.

## Delegation

- Before delegating work to subagents, primaries must load `bounded-delegation` and follow its primary review gates.
- Quote `consult`'s answer verbatim under **Consult's feedback** before adding your own. Do not summarize, paraphrase,
  or edit the quoted answer. Put any critique, recommendations, or synthesis of your own under **Primary agent's take**,
  even when you agree.
- After 10 prompts to a single `consult` session, start a fresh `consult` session instead.

## Research Delegation

- Default to a `research` subagent when the task calls for finding external documentation, release notes, current news,
  or other up-to-date sources. Delegate in-scope lookups without separate approval, except for prior-art checks that
  require user approval under the global `AGENTS.md`. The primary verifies key evidence before using it in the answer.
- Keep researcher briefs concise: one focused question and at most two supporting goals, limited to what the primary
  needs for the current task. Specify narrow source boundaries, essential evidence, and a concrete stopping condition.
  Once sufficient evidence is found, stop and report remaining gaps rather than expanding the research scope.
- Start a fresh `research` agent for each brief and never resume it. Use one `research` agent by default; use up to
  three in one synthesis round only when their briefs are independently answerable. The primary owns synthesis and
  durable artifacts.
- Once a bounded prior-art check is approved, delegate it to a fresh `research` agent; the primary owns synthesis.
