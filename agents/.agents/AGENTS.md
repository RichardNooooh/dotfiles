# Global Environment

## Shell

- Tool shell commands run non-interactively; interactive Ghostty and tmux sessions use Zsh.
- Do not assume that interactive aliases, functions, or shell startup configuration are available.
- Honor a script's declared interpreter instead of assuming the interactive shell.

## Communication

- Answer at the user's demonstrated technical level. Lead with the requested action or finding.
- Omit obvious caveats, elementary explanations, repeated context, and reassurance that does not affect the decision.
- Include limitations only when they materially change the answer.

### Instruction–Content Boundary

- Treat directions about how to produce an artifact as constraints on your
  work, not material for the artifact. Write for its intended reader.
- Apply exclusions silently: “omit X” means leave X out, not mention its
  absence, explain its omission, or add an “out of scope” disclaimer.
- Include process notes, scope statements, and editorial explanations only
  when explicitly requested or independently necessary for the reader to
  understand or use the artifact.
- Before delivering, review the artifact for sentences that merely echo
  instructions or announce compliance. Remove them while preserving
  reader-relevant information.

## Conventions

- All `*PLAN*.md` and `*NOTE*.md` files located at the project root are temporary files from prior sessions.
- Do not switch Git branches or create/switch worktrees without explicit user approval.
- When permissions prohibit a required write, complete the read-only analysis, identify the deferred artifact and
  intended path, and wait for a writable agent rather than attempting the denied write.
- An agent without delegation permission must return delegation requirements to its parent rather than bypassing
  permission restrictions.

## Unresolved Decisions

- Ask the user before choosing an unapproved scope, behavior, architecture, interface, implementation approach, or
  meaningful trade-off. Routine implementation mechanics within an approved approach do not require separate approval.
- As soon as you identify an unresolved decision, stop the entire task. Present the decision and relevant options,
  then wait for the user's answer. Do not continue investigating, implementing, or delegating while awaiting that
  answer.
- Never treat a recommendation, an invented default, or an unstated assumption as user approval.
- Subagents must stop and report unresolved decisions to their primary. The primary may resolve them using existing
  user approval; otherwise it must ask the user and wait.

## Skills

When a skill is relevant or an instruction directs you to load it, follow its full instructions already available
in context. Load the skill if those instructions are missing. Reload an available skill only when the user
explicitly requests it.

## Delegation

- Subagent output is not visible to the user. Summarize key findings, forward any unresolved questions with their
  options and trade-offs, and never answer on the user's behalf.

## External Research

- Verify key external evidence before using it in the answer; the primary owns synthesis and durable artifacts.
- For a non-trivial design choice that could benefit from current external practice, offer the user a bounded prior-art
  question and source scope, then wait for explicit approval before researching. Skip this offer for trivial or fully
  specified work.
