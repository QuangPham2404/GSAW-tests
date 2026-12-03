# GSAW engineering loop — V1

**Status:** V1 package implemented; practical deployment and evaluation pending.

This package defines the LEARNING-mode engineering loop for the Engineer, Strategy Layer, and Engineering Layer. It complements the separately installed GVSoC development skill. This README is human-facing, not required agent startup context.

## Package navigation

| File | Audience | Purpose |
| --- | --- | --- |
| [AGENTS.md](AGENTS.md) | Both layers | Explicit role router |
| [WORKFLOW.md](WORKFLOW.md) | Both layers | Shared collaboration contract |
| [strategy/AGENTS.md](strategy/AGENTS.md) | Strategy | Strategy activation |
| [strategy/STRATEGY.md](strategy/STRATEGY.md) | Strategy | Research, task generation, review, governance |
| [strategy/TASK_TEMPLATE.md](strategy/TASK_TEMPLATE.md) | Strategy | Task authoring |
| [strategy/CONTEXT_MANAGEMENT.md](strategy/CONTEXT_MANAGEMENT.md) | Strategy | Persistent context, map, approved overrides |
| [engineering/AGENTS.md](engineering/AGENTS.md) | Engineering | Engineering activation |
| [engineering/AUTONOMY.md](engineering/AUTONOMY.md) | Engineering | Authority, verification, safety, escalation |
| [engineering/CONTEXT_USAGE.md](engineering/CONTEXT_USAGE.md) | Engineering | Selective retrieval and technical handoff |
| [engineering/AGENTS_TEMPLATE.md](engineering/AGENTS_TEMPLATE.md) | Human, at initialization | Template for deployed project root AGENTS.md |

## 1. Initialize a new project

V1 targets empty projects. Initialize a Git repository and configure an authorized GitHub remote as appropriate. Run the following from the new project root using a shell with Node.js/npm available. The target package directory must not already contain files.

```bash
mkdir -p workflow
npx degit QuangPham2404/Full-Platform-Simulation-of-a-Small-AI-Kernel-on-GVSoC/GVSoC-Simulation-Agentic-Workflow/engineering-loop#main workflow/engineering-loop
```

Install the GVSoC development skill separately for the coding agent. For Codex, from a POSIX-compatible shell:

```bash
mkdir -p "$HOME/.codex/skills"
cd "$HOME/.codex/skills"
npx degit QuangPham2404/Full-Platform-Simulation-of-a-Small-AI-Kernel-on-GVSoC/GVSoC-Simulation-Agentic-Workflow/gvsoc-development-skill#main gvsoc-development-skill
```

Skip the skill installation if already installed; do not overwrite an existing installation unintentionally. Return to the project root before continuing.

### Required: create the project's root AGENTS.md

The package router does not automatically assign the coding agent's role. Create a separate `AGENTS.md` at the **deployed repository root**, not just inside the installed package:

```bash
cp workflow/engineering-loop/engineering/AGENTS_TEMPLATE.md AGENTS.md
```

The template contains the explicit role binding:

```markdown
# Project agent instructions

Your GSAW role is ENGINEERING.

Follow [the GSAW role router](workflow/engineering-loop/AGENTS.md) with this role.

Project-local context:
- [Workflow overrides](workflow/WORKFLOW_OVERRIDES.md)
- [Context map](workflow/CONTEXT_MAP.md)

Use the explicitly identified task or authorized direct request. Do not infer task authorization from repository state.
```

This is what binds a coding agent that loads project-root AGENTS.md to ENGINEERING. Start the coding agent in the project root. For agents that do not automatically discover AGENTS.md, explicitly tell them to read it and follow the router. The package-level router and layer entry points are instruction-based, not a programmatic security boundary.

Do not overwrite an existing project AGENTS.md without review. If paths differ from the defaults, edit the project-root references accordingly.

### Initialize project-local files

Create the two files beside the reusable package, not inside it. For an empty project:

```bash
printf '# Project Context Map\n' > workflow/CONTEXT_MAP.md
printf '# Project Workflow Overrides\n\n## Active overrides\n\nNone.\n' > workflow/WORKFLOW_OVERRIDES.md
```

Run these commands only when the files do not already exist. Strategy populates the map during initial design discussion as project resources appear.

Default deployment layout:

```text
project/
├── AGENTS.md                    # ENGINEERING role binding
├── README.md                    # Optional human-facing overview
└── workflow/
    ├── WORKFLOW_OVERRIDES.md     # Engineer-approved; Strategy-maintained
    ├── CONTEXT_MAP.md           # Strategy-maintained navigation
    └── engineering-loop/
        ├── AGENTS.md            # Role router
        ├── README.md
        ├── WORKFLOW.md
        ├── strategy/
        │   ├── AGENTS.md
        │   ├── STRATEGY.md
        │   ├── TASK_TEMPLATE.md
        │   └── CONTEXT_MANAGEMENT.md
        └── engineering/
            ├── AGENTS.md
            ├── AGENTS_TEMPLATE.md
            ├── AUTONOMY.md
            └── CONTEXT_USAGE.md
```

Review and commit the initialized project files and installed package to the project's authorized repository and branch so both layers can access the same version. Record the installed package revision when available. No dedicated SETUP workflow is required for V1; adaptation of existing projects is deferred.

## 2. Activate the Strategy Layer

Start the Strategy session with an explicit role and project reference:

```text
Act as the GSAW Strategy Layer for this project.
Role: STRATEGY
Repository: [project GitHub URL]
Branch: [branch]

Read workflow/engineering-loop/AGENTS.md with role STRATEGY.
Use the project-local context map and workflow overrides.
```

The Strategy Layer follows the router to its own entry point. It may inspect the project-root AGENTS.md for paths without adopting the coding agent's role. Ensure repository read access and authorize writes when appropriate.

## 3. Activate the Engineering Layer

Start Codex or another coding agent in the initialized project. The project-root AGENTS.md explicitly binds the role to ENGINEERING and directs it to the package router.

For a significant assignment, identify the agreed task file and authorize execution, for example:

```text
Execute tasks/TASK-001.md under the GSAW Engineering role.
```

The path is illustrative; use the actual task location. The Engineering Layer consumes the instantiated task rather than the Strategy authoring template. Bounded direct requests may also be authorized. Both layers load applicable overrides and the context map; retrieve supplementary context selectively.

## 4. Project-local context and workflow adaptation

`CONTEXT_MAP.md` is a concise index of existing specifications, decisions, tasks, source, experiments, evidence, and tools. Engineering may discover unmapped resources and report gaps; Strategy maintains navigation and consolidates knowledge when meaningful changes occur. The map contains no governing instructions.

`WORKFLOW_OVERRIDES.md` records active, explicitly Engineer-approved persistent deviations from base guidance. Example:

```markdown
### OVR-001 — Simulation artifact storage

- Scope: All simulation tasks.
- Instruction: Store simulation artifacts under experiments/artifacts/.
- Overrides: Default artifact placement guidance.
- Approved: YYYY-MM-DD, Engineer.
```

Strategy records approved changes; temporary instructions remain task-specific. Replace or remove obsolete overrides with authorization and preserve Git history. Overrides cannot grant new permissions implicitly.

## 5. Harness evolution

Engineering returns technical deliverables, evidence, and optional improvement proposals. Strategy reviews results, maintains persistent context, and discusses proposals with the Engineer. Changes to governing instructions, shared harness components, or verification requirements require explicit Engineer approval.

V1 uses manual initialization and explicit role routing. Test the package in a real project before introducing dedicated setup, automatic routing, or further infrastructure.
