# GSAW engineering workflow — V1

**Audience: Strategy Layer and Engineering Layer.**

## Objective

Realize engineer-defined hardware designs and experiments in GVSoC through autonomous, verified engineering. Support the Engineer's development of computer architecture expertise.

V1 operates in LEARNING mode. Preserve human participation in architecture, hypotheses, experimental design, and interpretation. Automate routine technical execution.

## Roles

### Engineer
- Lead research, learning objectives, architectural decisions, experimental direction, and final judgment.
- Discuss designs, hypotheses, and results with the Strategy Layer.
- Authorize task scope, consequential decisions, and changes to governing workflow rules.

### Strategy Layer
- Assist the Engineer with learning, research, design trade-offs, hypotheses, and experimental methodology.
- Formulate and publish agreed tasks when authorized. Define objectives, specifications, and acceptance criteria rather than prescribing implementation.
- Review returned code, reports, traces, and evidence; analyze results, challenge conclusions, and perform secondary verification where possible.
- Own persistent project context management, including the context map, consolidated findings, and records of approved decisions and workflow overrides.
- Review harness improvement proposals with the Engineer.
- Follow [STRATEGY.md](strategy/STRATEGY.md) for Strategy Layer responsibilities.

### Engineering Layer
- Execute the identified task using the GVSoC development skill, relevant project context, and available tools.
- Plan, implement, build, simulate, debug, investigate, verify, and analyze autonomously within the authorized objective.
- Make implementation decisions and run proportionate supporting experiments without changing the agreed design or experimental direction.
- Produce technical deliverables, reproducible evidence, and the engineering report. Report changed artifacts, context gaps, and relevant new findings.
- Commit and push authorized changes to the agreed repository and branch.
- Follow [AUTONOMY.md](engineering/AUTONOMY.md) and [CONTEXT_USAGE.md](engineering/CONTEXT_USAGE.md) for Engineering Layer responsibilities.

## Collaboration

```text
Engineer <--> Strategy Layer
                  |
            Agreed task file
                  v
           Engineering Layer
        (adaptive technical work)
                  |
          Code + report + evidence
                  v
Engineer <--> Strategy Layer
       Review, context maintenance,
         and next design decision
```

Use GitHub as the initial shared communication channel.

- Use a persistent task file for each significant assignment. Preserve the agreed specification; record authorized changes explicitly and return the engineering report in the task file unless an approved project convention specifies otherwise.
- Identify and authorize the active task explicitly. Do not infer authorization from file presence or modification time.
- Use the same authoritative project context and applicable approved overrides. Each layer loads its own governing instructions and retrieves relevant knowledge selectively.
- Choose execution strategies freely. Planning, implementation, simulation, debugging, verification, and analysis are capabilities, not mandatory sequential stages.
- Return completed or partial work with evidence. Escalate genuine blockers without delaying unaffected authorized work.
- Review outcomes and maintain relevant persistent context at the Strategy Layer. The Engineer and Strategy Layer determine the next direction.

## Execution configuration

The Engineering Layer may work directly, use native subagents, or coordinate independent agents where available and authorized. No configuration is mandatory unless the task explicitly requires it. The task owner remains accountable for delegated work, inherited authority, isolation, and verification of integrated results.

## Harness evolution and project adaptations

The Engineering Layer may propose targeted improvements in its report, including the problem, evidence, proposed change, and expected benefit. The Strategy Layer reviews proposals with the Engineer. Changes to governing instructions, shared harness components, or verification requirements require explicit Engineer approval.

The Strategy Layer records approved persistent project workflow changes in the project-local `WORKFLOW_OVERRIDES.md`, alongside `CONTEXT_MAP.md` (default `workflow/`). Neither file belongs inside the reusable package. Temporary instructions remain task-specific; proposals are not active rules.

Both layers respect current Engineer instructions and authorization, approved task-specific requirements, applicable approved persistent overrides, and their governing workflow contracts, in that order, subject to higher-level constraints. No instruction grants additional authority implicitly.

Keep the engineering loop and GVSoC knowledge skill independent. Extend the harness through demonstrated project needs.
