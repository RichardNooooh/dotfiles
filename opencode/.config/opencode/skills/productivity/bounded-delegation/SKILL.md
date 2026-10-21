---
name: bounded-delegation
description: Primary-owned workflow for delegating concise assignments to subagents, using safe parallelism and primary inspection before acceptance or dependent follow-on work. Use before delegating implementation, research, exploration, design, or review work.
---

# Bounded Delegation

The primary owns decomposition, sequencing, integration, and acceptance. Subagents execute bounded assignments;
they do not take over the entire multi-stage effort. Preserve specialized workflow constraints, including the
global Research Delegation rules and isolation between independent review axes.

## 1. Bound the next assignment

Choose one coherent outcome that the primary can inspect and accept independently. Split backlogs, unrelated
outcomes, and dependent phases into separate assignments. Delegate the next reviewable increment, not the whole
plan with instructions to implement, integrate, review, and keep fixing until everything is complete.

Keep the workload concise, not merely the prompt. Include enough context for correct execution; a word limit,
short brief, or small file count does not make a large assignment bounded. Focused implementation and its tests
can belong to the same outcome.

Each brief specifies:
- The outcome and relevant context, paths, and evidence.
- Scope, ownership, exclusions, and existing user-approved decisions.
- Acceptance criteria and appropriate validation.
- A stopping condition and a return report covering changes or findings, commands and results, and unresolved
  concerns. Unresolved decisions go back to the primary rather than being guessed or expanding the assignment.

Ready when the outcome has an explicit acceptance check and does not require the subagent to own later phases.

## 2. Dispatch independent work

Run concise assignments in parallel when they have independent inputs and non-overlapping ownership. Do not
dispatch dependent follow-on work against an unaccepted result. When safe parallelism is unavailable, use short
serial assignments rather than combining dependent phases into one large brief.

Preserve isolation where required: independent reviewers receive their own briefs and evidence, not each other's
findings. Follow specialized limits on agent count and fresh versus continued sessions.

Ready when every dispatched assignment can finish within its own scope without relying on another unaccepted result.

## 3. Apply the primary review gate

After each assignment completes, inspect the relevant changes or cited evidence yourself. Compare the actual
result with the assignment's scope and every acceptance criterion. Check validation evidence and perform focused
checks appropriate to the result; do not accept success solely because the subagent reports completion.

Additional subagent validation can supplement this inspection, not replace it. For parallel work, apply the gate
to each result and check integration before relying on the combined outcome.

The gate ends with either acceptance supported by inspected evidence, or a specific gap. Resolve gaps through a
separate bounded correction or clarification assignment and inspect the result again. If a gap requires an
unapproved decision, follow the global Unresolved Decisions rules and stop.

## 4. Delegate the next increment

Only accepted results become inputs to dependent follow-on assignments. Update the remaining work from inspected
results, then repeat the cycle. Independent approved work may remain parallel; primary inspection is not a reason
to serialize unrelated assignments.

Finish when all required outcomes have passed the primary review gate and the workflow's integration and final
validation requirements are satisfied. Report accepted results, validation, and any remaining limitations.
