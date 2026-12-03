# TASK 1 — Basic Matrix-Vector Multiplication Accelerator

Type: IMPLEMENTATION + VALIDATION

## Objective

Implement and simulate a simple GVSoC platform containing a custom Matrix-Vector Multiplication Accelerator (MVMA) that performs multiplication of a 4×4 matrix with a 4×1 vector, producing a 4×1 result vector.

Demonstrate and verify the complete data flow between the CPU, accelerator, interconnect, and memory.

## Context

This is the initial implementation of the project and a proof-of-concept test of the GSAW V1 engineering workflow.

Prioritize functional correctness, simplicity, observability, and reproducibility over architectural complexity or performance optimization.

## Specifications

### 1. Platform architecture

The simulated platform shall contain:

- **CPU:** Controls the computation, communicates with the MVMA, prints results, and manages result storage and retrieval.
- **Memory:** Stores the computation results.
- **Interconnect:** Facilitates communication between the platform components.
- **MVMA:** A custom GVSoC component responsible for matrix-vector multiplication.

### 2. Mathematical operation

The MVMA shall accept a 4×4 input matrix A and a 4×1 input vector x.

The accelerator shall compute y = Ax, where y[i] = sum(A[i][j] × x[j]), for j = 0, 1, 2, 3.

The output shall be a 4×1 vector.

Use signed integer arithmetic with a suitable data width. Select input values that avoid arithmetic overflow.

### 3. Functional data flow

1. The CPU obtains the input matrix and vector.
2. The CPU transfers both inputs to the MVMA through the interconnect.
3. The MVMA performs the matrix-vector multiplication.
4. The CPU retrieves the computed result vector from the MVMA.
5. The CPU prints the computed result vector.
6. The CPU writes the result vector to memory through the interconnect.
7. The CPU reads the stored result vector back from memory.
8. The CPU prints the retrieved values and a success message if the memory readback matches the accelerator output.

The matrix-vector multiplication itself must be performed by the MVMA, not by the CPU.

### 4. Simulation traces

Implement and enable appropriate GVSoC simulation traces that provide visibility into:

- CPU communication with the MVMA.
- Input data received by the MVMA.
- Accelerator computation start and completion.
- Accelerator computation progress, including intermediate values where appropriate.
- Result availability and retrieval.
- Memory writes and subsequent readback operations.

The traces shall provide sufficient information to reconstruct and verify the complete functional data flow.

## Acceptance criteria

- The platform builds and runs successfully in GVSoC.
- All four required platform components are implemented and connected.
- The MVMA correctly computes the 4×4 matrix and 4×1 vector multiplication.
- The computed results match an independently calculated mathematical reference.
- The CPU successfully retrieves and prints the accelerator output.
- The CPU successfully writes the output vector to memory and reads it back.
- All memory readback values match the accelerator output.
- The CPU prints a success message only when the memory readback is correct.
- Simulation traces are generated, inspected, and verified against the intended functional data flow.
- The simulation and verification procedures are reproducible using documented commands.

Report verification evidence for each applicable acceptance criterion. Do not treat successful simulation execution alone as proof of functional correctness.

## Boundaries

- Keep the platform and accelerator implementation simple.
- No performance optimization, power modeling, or architectural exploration is required.
- The matrix and vector dimensions shall remain fixed at 4×4 and 4×1 for this task.
- Implementation details, including the memory map, communication protocol, accelerator internal organization, timing model, and input initialization method, are delegated to the Engineering Layer.
- Supporting verification experiments may be performed within the authorized scope.
- Follow the active GSAW Engineering Layer instructions and project-local workflow rules.

## Deliverables

- Working GVSoC platform implementation.
- Custom MVMA component implementation.
- CPU application implementing the specified data flow.
- Build and simulation configuration.
- Simulation traces and relevant execution logs.
- Mathematical reference and verification evidence.
- Reproduction commands.
- Completed engineering report below.
- Commit and push the authorized implementation and deliverables to the project repository on branch `main`.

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
