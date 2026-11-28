---
description: Research a task, align on decisions, and write a detailed implementation plan artifact before any code changes.
agent: plan
subagent: false
---

# Design Plan

Plan the requested work thoroughly and produce an implementation plan artifact for user approval. Do not make code changes or run modifying commands; creating and updating the plan artifact under `~/.opencode/plan/<slug>/` is explicitly requested and permitted in Plan mode.

## Process

### 1. Research and align

1. Read every applicable `AGENTS.md`, `CONTEXT.md`, ADR, and relevant code or tests along the affected paths before proposing a design.
2. Give brief verbal updates as you research so the user can follow your steps and reasoning.
3. Delegate read-only codebase inspection to `explore` or external documentation lookups to `research` when helpful, following `OPENCODE.md`.
4. Surface ambiguities, unstated assumptions, and unresolved design decisions using the `question` tool (or concise questions) and wait for answers before finalizing the plan.

Ready for Step 2 when the affected code paths are inspected and no blocking decisions remain unapproved.

### 2. Write the Implementation Plan artifact

Choose a concise kebab-case `<slug>` for the task and write the plan to:

`~/.opencode/plan/<slug>/implementation-plan.md`

When iterating on an existing plan in the same session or task, update the existing file in place rather than creating duplicates.

Include only sections that apply; omit irrelevant sections silently. Make the document concrete enough for an informed approval decision—include explicit code snippets or diffs, exact file paths, Mermaid diagrams where structure or flow benefits from a visual, and exact verification commands.

### 3. Present for approval

After creating or updating the artifact, **do not re-summarize its contents in chat**. Point the user to the artifact with a clickable `file://` link (`[implementation-plan.md](file:///home/rnoh/.opencode/plan/<slug>/implementation-plan.md)`), call out only key review items or open questions needing input, and wait for feedback or approval.

Once the user approves the plan, remind them to switch to the `build` agent (or run `/execute-plan`) to implement it. Do not implement changes in Plan mode.

## Implementation Plan Format

Use this structure, omitting irrelevant sections:

```markdown
# <Plan Title>

## Goal Description
Brief description of the problem, relevant background context, and what the change accomplishes.

## User Review Required
Critical items requiring explicit attention (breaking changes, permission updates, significant trade-offs). Highlight critical items with GitHub alerts (`> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`).

## Open Questions
Any unresolved design or clarifying questions that affect the plan, using GitHub alerts where critical.

## Proposed Changes
Group files logically by component (dependencies first) and separate components with `---` horizontal rules.

### <Component Name>
Summary of changes in this component, with explicit code snippets, diffs, or diagrams.

#### [NEW] [filename](file:///absolute/path/to/file)
#### [MODIFY] [filename](file:///absolute/path/to/file#L10-L25)
#### [DELETE] [filename](file:///absolute/path/to/file)

## Verification Plan
How changes will be verified after implementation.

### Automated Tests
Exact commands to run automated checks and tests.

### Manual Verification
Concrete manual checks for the user or implementing agent.
```

## Artifact Formatting Rules

- **File links:** Use clickable Markdown links with `file://` absolute paths and basenames as link text (e.g., `[opencode.jsonc](file:///home/rnoh/.dotfiles/opencode/.config/opencode/opencode.jsonc#L395-L408)`).
- **GitHub alerts:** Use `> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, and `> [!CAUTION]` strategically. Never nest alerts or place two alerts consecutively.
- **Mermaid diagrams:** Use fenced `mermaid` blocks only for supported types (`flowchart TD/LR`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`, `xychart-beta`). Quote node labels containing special characters like parentheses or brackets (`id["Label (Extra)"]`) and avoid HTML tags in labels.

$ARGUMENTS
