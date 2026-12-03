# GSAW V1 — Role routing

Use the role explicitly assigned to this session by the Engineer or the applicable project entry point.

- ENGINEERING: follow [engineering/AGENTS.md](engineering/AGENTS.md).
- STRATEGY: follow [strategy/AGENTS.md](strategy/AGENTS.md).

Load only the entry point for the assigned role. Do not infer or switch roles based on task type, file presence, or directory traversal. If the role is missing or conflicting, ask the Engineer to resolve it before proceeding.

The deployed project's root AGENTS.md binds coding sessions to ENGINEERING; Strategy sessions are bound explicitly by the Engineer. Reading that project file during Strategy review does not change the Strategy role.

Role assignment does not authorize a task or expand permissions.
