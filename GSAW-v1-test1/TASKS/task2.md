# TASK 2 — Scale MVMA to 128×128

Type: IMPLEMENTATION + VALIDATION

## Objective

Extend the existing TASK 1 GVSoC implementation to multiply a 128×128 matrix by a 128×1 vector, producing a 128×1 result vector. Preserve the established platform architecture and functional behavior.

## Context

- [TASK 1 specification and engineering report](task1.md) — Accepted baseline design and verification evidence.
- [Existing implementation and simulation utilities](../mvma/) — Starting point for this extension.

## Specifications

- Change the matrix dimensions to 128×128 and the input and output vector dimensions to 128×1.
- Compute y = Ax, where y[i] = sum(A[i][j] × x[j]), for j = 0, …, 127.
- Retain the CPU, memory, interconnect, and custom MVMA architecture, signed integer arithmetic, and existing logical communication protocol.
- Preserve the TASK 1 functional sequence: the CPU obtains inputs, transfers them to the MVMA, triggers computation, retrieves and prints the complete result vector, writes it to RAM, reads it back, prints the readback vector, and reports success only if every value matches.
- The MVMA, not the CPU, performs the matrix-vector multiplication.
- Retain equivalent simulation trace coverage and verification, including the normal and memory-readback fault scenarios established in TASK 1.
- Adapt dimension-dependent implementation details as necessary. Select reproducible input values that avoid arithmetic overflow.

## Acceptance criteria

- The extended platform builds and runs successfully in GVSoC.
- All 16,384 matrix elements and 128 vector elements are transferred correctly to the MVMA.
- All 128 accelerator output elements match an independently calculated mathematical reference.
- The CPU retrieves and prints all 128 results, stores them in RAM, reads all 128 values back, and prints them.
- The normal run confirms equality of all accelerator and RAM readback values, prints success, and exits successfully.
- The fault run detects an intentionally corrupted RAM value, suppresses the success message, and exits unsuccessfully.
- Simulation traces are generated, inspected, and verified for operand transfers, computation progress and completion, result retrieval, and memory transactions, consistent with the implemented timing model.
- Updated verification and reproduction commands demonstrate the above criteria for the enlarged dimensions.

Report evidence for each applicable acceptance criterion.

## Boundaries

- Extend the existing implementation rather than redesigning the platform.
- The only intended architectural specification change is the matrix and vector dimensions. Preserve the established behavior and timing model; dimension-dependent adjustments are permitted.
- Adapt address mappings, storage, polling limits, output formatting, verification utilities, and other implementation details as needed to support the larger dimensions.
- No performance optimization, power modeling, or additional architectural exploration is required.
- Preserve TASK 1's historical report and verification evidence; keep the baseline revision and its evidence identifiable and accessible through Git.
- Follow the active GSAW Engineering Layer instructions and project-local workflow rules.

## Deliverables

- Updated MVMA platform, accelerator, and CPU application.
- Updated build, simulation, and verification utilities as needed.
- TASK 2 simulation traces, execution logs, independent mathematical reference, and verification evidence.
- Reproduction commands and the completed engineering report below.
- Commit and push authorized deliverables to branch `main`.

---

## Engineering report

### Outcome

Status: [COMPLETE | PARTIAL | BLOCKED | FAILED]

### Work and findings

[Work performed, significant implementation choices, supporting experiments, and findings. Preserve the agreed specification and record authorized changes explicitly.]

### Verification

[Expected versus observed behavior, checks performed, evidence references, and passed/failed/unverified criteria.]

### Artifacts

[Changed files, evidence paths, relevant revisions, configurations, inputs, and reproduction commands. Reference existing records where possible; identify unpublished evidence and publication status.]

### Issues and follow-up

[Failures, limitations, pending work, context gaps or stale navigation, and decisions requiring review. Include sufficient state to resume when needed. The Strategy Layer maintains persistent context.]

### Harness feedback (optional)

[Problem, supporting evidence, proposed improvement, and expected benefit. Omit if none. Proposals are not active instructions; Engineer approval is required before changing the harness.]
