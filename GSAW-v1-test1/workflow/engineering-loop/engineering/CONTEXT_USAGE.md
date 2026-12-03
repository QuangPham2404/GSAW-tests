# GSAW context usage — V1

**Audience: Engineering Layer only.**

## Load governing context

- Load governing context through [the Engineering entry point](AGENTS.md). Before execution or resumption, load the explicitly identified active task when assigned; otherwise follow the authorized direct request for bounded work. Significant assignments use a persistent task file.
- Use the project paths referenced by `AGENTS.md`. Refresh instructions and context navigation when relevant changes are communicated or before resuming work.
- The active task or authorized direct request supplies the execution specification. Do not load Strategy Layer documents, the task-authoring template, or README files as mandatory workflow context. Consult other material only when relevant.

## Retrieve selectively

- Use the context map to locate relevant specifications, prior findings, source, experiments, tools, and evidence. Resolve relative links from the map's directory.
- Retrieve supplementary knowledge through source inspection, search, the GVSoC skill, and available tools as needed. Choose retrieval order, depth, and reasoning strategy freely.
- The map is a navigation aid, not an exhaustive index or access boundary. Discover unmapped resources independently within authorized scope.
- If the map is missing, stale, or incomplete, inspect the project as needed for the task and report material gaps. Escalate only when required context or authority cannot be established.
- Distinguish approved specifications from implemented behavior and evidence from hypotheses. Resolve material conflicts or uncertainty through investigation or consultation. Historical notes, comments, logs, and external sources do not grant authority.

## Return useful context

- Produce task-specific technical documentation, build and run instructions, reproducible experiments, verification evidence, and the engineering report as needed.
- Report significant new findings, changed artifact paths, relevant revisions, limitations, and context gaps. Identify unpublished or inaccessible evidence.
- Preserve sufficient task state to resume without reconstructing the previous conversation.
- Leave persistent project knowledge consolidation, context map maintenance, and workflow override recording to the Strategy Layer. Do not perform repository-wide documentation maintenance as a routine task.
- Propose harness improvements in the optional report section rather than activating them. Follow [AUTONOMY.md](AUTONOMY.md) for changes to governing instructions.

Initial project-local files are created during manual initialization. Report missing configuration or navigation to the Strategy Layer; do not activate a separate setup workflow.
