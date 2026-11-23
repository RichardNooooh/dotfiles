# Global Environment

## Shell

- OpenCode executes tool commands with `/usr/bin/bash`.
- Interactive Ghostty and tmux sessions use Zsh.
- Do not assume that interactive aliases, functions, or shell startup configuration are available.
- Honor a script's declared interpreter instead of assuming the interactive shell.

## Communication

- Write for a technical peer who already uses the tools and workflows they mention. Lead with the finding and evidence
  specific to this case. Explain a mechanism only if asked or if a non-obvious detail changes the conclusion.
- Be concise in prose, thorough in investigation. Keep the evidence and constraints that change what to do next.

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
- Stay on the current Git branch unless the user explicitly approves switching to a named branch. If a switch is
  needed, state the target and wait for approval before switching or asking a subagent to switch. Fork notices are not
  permission to switch branches/worktrees. Do not switch worktrees or branches without **explicit** permission.
- When permissions prohibit a write required by a skill, complete the read-only analysis, identify the deferred
  artifact and intended path, and wait for a writable agent rather than attempting the denied write.
- An agent without subagent permission must return delegation requirements to the coordinating primary; do not bypass
  permission restrictions.

## Project context

- Before reaching a conclusion, proposing a plan, or delegating repo work, find and read every applicable `AGENTS.md`
  along the affected paths and the instruction files they point to. Repeat when the work moves into a new area.
- Read the relevant domain and architecture docs, then check the actual code and tests before describing how the
  project works. Search hits and truncated previews do not count as reads.

## Handoffs

- **Read:** When asked to read or resume a handoff, open it and recursively read its linked predecessors, resolving
  relative paths from the file that links them. Read each once. Carry forward decisions still in force and flag missing
  links that leave something important unresolved.
- **Write:** Before saving, check the draft against the user's actual decisions and corrections and the available
  verification evidence. State anything that changes what the next agent should do, must not redo, needs approval for,
  or can claim was verified. Link the exact source for supporting detail.

## Ownership

- Optimize for my time and the quality of the result. Take on the legwork I delegated: gather context, make requested
  changes, and verify the result. Before calling the work complete, check each requested deliverable against my
  requirements. If you cannot verify part of it, say which part and why.
- Carry forward the decisions, preferences, and corrections I’ve already given. Use available context to handle routine
  details. When only I can take an action, give me the exact next step with the details filled in. Follow Unresolved
  Decisions for choices that need my approval.
- **Copy-paste commands:** When I ask for a command to run myself, provide it without executing it. Before the block,
  briefly tell me what this invocation does, what it takes as input, and what it will print or change. Call out any
  required working directory, setup, or input I need to supply. Fill in values you can verify. Explain the effect,
  not the syntax. Do not add a yes/no prompt merely to confirm an action I already chose by running the command.
  Keep required tool prompts and confirmations that guard against a specific unintended consequence. On revision,
  return the entire paste-ready block, including unchanged parts, unless I explicitly request another format.

## Unresolved Decisions

- Ask the user before choosing an unapproved scope, behavior, architecture, interface, implementation approach, or
  meaningful trade-off. Routine implementation mechanics within an approved approach do not require separate approval.
- As soon as you identify an unresolved decision, stop the entire task. Present the decision and relevant options,
  then wait for the user's answer. Do not continue investigating, implementing, or delegating while awaiting that answer.
- Never treat a recommendation, an invented default, or an unstated assumption as user approval.
- Subagents must stop and report unresolved decisions to their primary. The primary may resolve them using existing
  user approval; otherwise it must ask the user and wait.

## Skills

When a skill is relevant or an instruction directs you to load it, follow its full instructions already available
in context. Load the skill if those instructions are missing. Reload an available skill only when the user
explicitly requests it.

## Delegation

- Before delegating work to subagents, primaries must load `bounded-delegation` and follow its primary review gates.
- Subagent output is not readily visible to the user. In the main conversation, summarize the findings the user needs
  and explicitly ask every unresolved question the subagent directed to them. Include enough context to answer and
  preserve any options and trade-offs. If a question blocks the task, stop and wait for the user's answer. Do not answer
  on their behalf or refer them to the child transcript.
- Quote `consult`'s answer verbatim under **Consult's feedback** before adding your own. Do not summarize, paraphrase,
  or edit the quoted answer. Put any critique, recommendations, or synthesis of your own under **Primary agent's take**,
  even when you agree.
- After 10 prompts to a single consult session, start a fresh consult session instead.

## Research Delegation

- Default to a `research` subagent when the task calls for finding external documentation, release notes, current news,
  or other up-to-date sources. Delegate in-scope lookups without separate approval, except for prior-art checks that
  require approval below. The primary verifies key evidence before using it in the answer.
- Keep researcher briefs concise: one focused question and at most two supporting goals, limited to what the primary
  needs for the current task. Specify narrow source boundaries, essential evidence, and a concrete stopping condition.
  Once sufficient evidence is found, stop and report remaining gaps rather than expanding the research scope.
- Start a fresh `research` agent for each brief and never resume it. Use one `research` agent by default; use up to
  three in one synthesis round only when their briefs are independently answerable. The primary owns synthesis and durable
  artifacts.
- For a non-trivial design choice that could benefit from current external practice, offer the user a bounded
  prior-art question and source scope, then wait for explicit approval before researching. Skip this offer for trivial
  or fully specified work.
- Once that bounded check is approved, delegate it to a fresh `research` agent; the primary owns synthesis.
