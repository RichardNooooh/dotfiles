# Engineering

Engineering workflows and loadable skills for taking work from an idea to a reviewed implementation. Commands are the adaptation boundary for upstream workflows that require explicit user invocation; loadable skills are model-invoked when their triggers apply.

## Slash Workflows

- **[ask-skills](../../commands/ask-skills.md)** - Route a situation to the right workflow or loadable skill.
- **[design-plan](../../commands/design-plan.md)** - Research a task in read-only Plan mode, align on decisions, and write a detailed implementation plan artifact to `~/.opencode/plan/<slug>/implementation-plan.md`.
- **[grill-with-docs](../../commands/grill-with-docs.md)** - Relentlessly sharpen a plan or design while building its domain glossary and ADRs.
- **[implement](../../commands/implement.md)** - Implement work from a spec or tickets, using TDD at agreed seams and a final code review; commit only when the user explicitly requests it.
- **[improve-codebase-architecture](../../commands/improve-codebase-architecture.md)** - Scan a codebase for deepening opportunities, present them in a visual HTML report, then grill through a selected candidate.
- **[setup-skills](../../commands/setup-skills.md)** - Configure the issue tracker, triage labels, and domain-document layout that the engineering workflows use.
- **[to-spec](../../commands/to-spec.md)** - Synthesize the current conversation into a buildable spec and publish it to the configured issue tracker.
- **[to-tickets](../../commands/to-tickets.md)** - Turn a plan, spec, or conversation into tracer-bullet tickets with explicit blocking edges.
- **[triage](../../commands/triage.md)** - Categorize, verify, and prepare issues or external pull requests for the appropriate next step.
- **[wayfinder](../../commands/wayfinder.md)** - Map a huge, uncertain effort as decision tickets and resolve them until the route to the destination is clear.
- **[writing-great-skills](../../commands/writing-great-skills.md)** - Manual wrapper that loads `writing-for-agents` to write or edit skills.
- **[wait-what](../../commands/wait-what.md)** - Standalone command that re-pitches the previous message with context in Simplified Technical English.

## Loadable Skills

- **[code-review](code-review/SKILL.md)** - Review changes since a fixed point for both repository standards and fidelity to the originating spec, using parallel subagents where appropriate.
- **[codebase-design](codebase-design/SKILL.md)** - Use a shared vocabulary for designing deep modules, clean seams, and testable interfaces.
- **[diagnosing-bugs](diagnosing-bugs/SKILL.md)** - Diagnose hard bugs and performance regressions by first building a tight feedback loop, then fixing with a regression test.
- **[domain-modeling](domain-modeling/SKILL.md)** - Build and sharpen the project's domain terminology, glossary, and architectural decisions.
- **[prototype](prototype/SKILL.md)** - Build throwaway logic or UI prototypes to answer a focused design question.
- **[research](research/SKILL.md)** - Produce a durable cited Markdown research artifact in the repository from a bounded investigation of high-trust primary sources; not for routine documentation lookup or API fact-finding.
- **[resolving-merge-conflicts](resolving-merge-conflicts/SKILL.md)** - Resolve an in-progress merge or rebase by tracing and preserving each side's intent, then verify and finish it.
- **[tdd](tdd/SKILL.md)** - Build features or fixes test-first with a red-green-refactor loop at agreed seams.
