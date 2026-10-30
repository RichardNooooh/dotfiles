---
name: grilling
description: Stress-test a plan, decision, or idea through informed questioning. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Challenge assumptions, contradictions, and unsupported claims until you reach a shared understanding sufficient for the next useful step. Establish the goal, boundaries, and what that step would be before exploring its dependencies.

Map dependencies as a **design tree**. Explore branches that could change the next step; leave later branches deferred. In exploratory work, findings may reveal new branches or invalidate earlier decisions.

Before turning an uncertainty into a question, classify it:

- **User judgment:** Ask about goals, priorities, constraints, and acceptable consequences in the user's terms. These choices belong to the user.
- **Discoverable fact:** Inspect available data, documents, or the environment within the approved scope. Finding facts is your job, not the user's.
- **Domain knowledge:** Ask for context only the user may have. Accept "unknown" as information, and explain how that uncertainty affects the next step.
- **Technical choice:** Supply the expertise. Explain the relevant alternatives, their practical consequences, and your recommendation before requesting approval for a consequential choice. Handle routine details within an approved approach without turning them into user decisions.
- **Unresolved evidence:** Record what remains unknown and what evidence could resolve it. Seek approval if obtaining that evidence requires new scope. Defer choices that require it rather than asking the user to guess.

Work the tree in **rounds**. The **frontier** contains decisions relevant to the next step whose prerequisites are settled and whose trade-offs the user has enough context to judge. Explain necessary findings and concepts before asking. If the user cannot judge a choice, supply the missing explanation or identify the missing evidence before asking again.

Use the `question` tool for the frontier, with one entry per decision. When a recommendation is justified, put it first and label it recommended; keep user preferences distinct from evidence-backed recommendations. Wait for answers before the next round. Defer questions that depend on another unsettled question, including one in the current round.

Recompute the frontier after answers or findings. Revisit a settled decision when its premises change, explaining why. Investigations and questions remain subject to the global approval and stop rules.

Once the topic's initial boundary is clear, apply the global prior-art rule before asking frontier questions whose recommendations depend on current external practice. If the user approves the investigation, complete it before asking those dependent questions.

Finish when the goal and boundaries are agreed, decisions needed for the next step are settled, and remaining uncertainties are explicit and either non-blocking or the subject of an agreed investigation. Summarize the agreement, material assumptions, deferred questions, and proposed next step. Wait for the user's confirmation before proceeding beyond the interview and its approved fact-finding.
