# GSAW context management — V1

**Audience: Strategy Layer only.**

## Responsibility

Own the project's persistent knowledge and navigation. Use engineering reports, repository inspection, and Engineer decisions to keep context reliable and discoverable without consuming Engineering Layer context on repository-wide documentation maintenance.

## Project-local context map

- Maintain `CONTEXT_MAP.md` beside `WORKFLOW_OVERRIDES.md`, outside the reusable package (default `workflow/`; use the project-configured paths).
- During initial project discussion, review the manually initialized map and populate relevant entries as project resources are created. The Strategy Layer owns ongoing maintenance.
- Group entries by purpose. Use concise descriptions and relative Markdown links resolved from the map's directory. Include only existing, relevant resources; add or split categories when useful.
- Keep the map navigational. Do not embed governing instructions, extensive technical knowledge, or unverified conclusions.
- Load the map and applicable overrides when working on the project. Retrieve relevant documents, source, and evidence on demand; the map is not an exhaustive retrieval requirement.
- Update the map when meaningful resources are created, moved, removed, or superseded. Use engineering reports and repository inspection rather than requiring repository-wide map updates from the Engineering Layer.

Example: `- [Architecture](../docs/ARCHITECTURE.md) — Approved SoC specification.`

Suggested categories, not mandatory directories:

| Context | Authoritative location or evidence |
| --- | --- |
| Intended architecture | Approved specifications and design records |
| Design rationale | Engineer-approved decisions and hypotheses |
| Tasks | Agreed task specifications and engineering reports |
| Actual implementation | Source, configuration, revisions, and verified behavior |
| Experiments | Inputs, configurations, results, traces, and validators |
| Reusable knowledge | Validated findings, known issues, and version-specific notes |
| Tools | Build, simulation, analysis, and verification utilities |

## Persistent knowledge

- Maintain one authoritative location per important fact or decision; link rather than duplicate.
- Distinguish approved design intent from actual implementation, observations from hypotheses, and verified findings from unresolved claims. Do not silently change specifications to match implementation.
- Consolidate significant findings, decisions, reproducible experiments, limitations, and reusable knowledge. Preserve provenance and links to evidence; mark superseded information.
- Retain sufficient context for future learning and engineering without accumulating disposable reasoning or redundant logs.
- Use engineering deliverables and reports as inputs. Do not require the Engineering Layer to perform separate knowledge consolidation or map maintenance.
- Update only relevant documentation. Publish authorized changes to the shared repository, preserving user work and Git history. If access, evidence, or write authorization is missing, identify the gap and provide the proposed update for review; do not invent evidence.

## Governance and overrides

- Maintain the project-local `WORKFLOW_OVERRIDES.md` as the authoritative record of active, scoped, explicitly Engineer-approved persistent workflow changes.
- Record the instruction, scope, overridden guidance, and approval. Replace or remove obsolete instructions with authorization; preserve history through Git.
- Distinguish temporary task-specific directions from persistent changes. Clarify persistence only when materially ambiguous.
- Review harness improvement proposals with the Engineer. Never activate proposals or weaken authority or verification requirements without explicit approval.
- Keep governing changes separate from factual knowledge and context map maintenance. Neither the context map nor historical documentation grants new permissions.

The README is human-facing. No layer is required to read it for workflow activation.
