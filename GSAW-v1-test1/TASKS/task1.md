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

Status: COMPLETE

### Work and findings

The GVSoC target connects a stock RV64IM CPU, a router, 1 MiB of RAM, and the custom MVMA on a shared 100 MHz clock. An ELF loader initializes RAM and boots the CPU. The bare-metal program transfers 16 matrix elements followed by four vector elements, issues a start command, polls for completion, and reads the four result words. It prints the output, stores and reloads it through the router, then compares the vectors element by element.

| Region or register | Byte address | Access |
| --- | --- | --- |
| RAM | `0x00000000–0x000fffff` | Code, stack and data |
| Result storage in RAM | `0x00080000–0x0008000f` | Four aligned 32-bit stores and loads |
| Matrix | `0x20000000–0x2000003f` | Sixteen aligned 32-bit writes in row-major order |
| Vector | `0x20000040–0x2000004f` | Four aligned 32-bit writes |
| Command | `0x20000050` | Write 1 to start |
| Status | `0x20000054` | Read IDLE (0), BUSY (1), DONE (2) or ERROR (3) |
| Result | `0x20000058–0x20000067` | Four aligned 32-bit reads after DONE |

The MVMA computes one row per clock event, 16 cycles apart. The four multiply-accumulate steps in a row share a timestamp. It multiplies signed 32-bit operands, checks accumulation in signed 64-bit arithmetic, and checks the final narrowing to a signed 32-bit result. The CPU initializes data, drives the MMIO protocol, and handles printing and memory I/O. No task specification changes were needed.

### Verification

The independent Python reference used the matrix rows `(1, -2, 3, 4)`, `(-5, 6, 0, 2)`, `(7, 1, -3, 0)`, and `(0, -4, 2, -6)` with `x = (2, -3, 4, -1)`.

| Row | Reference products | Reference result | Observed result | Simulated cycle |
| --- | --- | ---: | ---: | ---: |
| 0 | 2, 6, 12, −4 | 16 | 16 | 184 |
| 1 | −10, −18, 0, −2 | −30 | −30 | 200 |
| 2 | 14, −3, −12, 0 | −1 | −1 | 216 |
| 3 | 0, 12, 8, 6 | 26 | 26 | 232 |

| Acceptance criterion | Evidence |
| --- | --- |
| Build and run in GVSoC | The simulator, platform, model, and both firmware variants built. The normal simulation exited 0. [Build summary](../mvma/evidence/build-summary.log) · [Normal run](../mvma/evidence/normal.log) |
| Four components connected | The target wiring and router table show both mapped endpoints. The verifier matched CPU load/store requests to router requests and their MVMA or RAM endpoints in trace order. [Target](../mvma/mvma_soc.py) · [Normal run](../mvma/evidence/normal.log) |
| Accelerator computes the required dimensions and matches an independent reference | All 20 received inputs, 16 products and running sums, four completed rows, and four read results matched. Start occurred at cycle 168, followed by eight BUSY polls and completion at cycle 232. [Accelerator](../mvma/mvma.cpp) · [Verification log](../mvma/evidence/verification.log) |
| CPU retrieves and prints the result | Four result reads followed DONE. The CPU printed `MVMA output 16 -30 -1 26` before the first result store. [Normal run](../mvma/evidence/normal.log) |
| CPU stores and reloads the result and every word matches | The CPU issued four stores followed by four loads at `0x80000`, `0x80004`, `0x80008` and `0x8000c`. Both the router and RAM traced the transactions. The CPU printed `RAM readback 16 -30 -1 26` after the final load. [Normal run](../mvma/evidence/normal.log) |
| Success message depends on the RAM comparison | The normal run printed the success message. The fault firmware overwrote `0x80008` with zero after the four stores. It printed `RAM readback 16 -30 0 26` and `FAIL: RAM readback mismatch`, omitted the success message, and exited 1. [Firmware](../mvma/main.c) · [Fault run](../mvma/evidence/fault.log) |
| Traces generated, inspected and verified | Reviewed the start, row computation, completion, result reads, and RAM transactions in the captured logs. The verifier checks request addresses, order and direction, accelerator values, timing, and CPU console output. [Verifier](../mvma/verify.py) · [Verification log](../mvma/evidence/verification.log) |
| Procedures reproducible | The script builds a task-local target and both ELF variants, selects CPU LSU, router, RAM and MVMA debug traces, checks exit statuses, and runs the verifier. [Runner](../mvma/run.sh) |

### Artifacts

- [Target and build inputs](../mvma/) contain the Python platform, C++ MVMA, register definitions, CPU application, startup assembly, linker script, runner and independent verifier.
- [Evidence](../mvma/evidence/) contains the build summary, normal and fault console logs with interleaved GVSoC traces, and the verification log. The runner strips terminal color codes. Port pointer values can vary across runs.
- The full build log, binaries, generated configurations, and raw console captures are generated under the ignored `mvma/build/` directory. The source and evidence under `mvma/evidence/` are included in the task commit.

The runs used GVSoC `d66f7587c4b7709ffcc805c960acc18f994614be`, core `6ea97f10fc7142b1a7891261b8e916e172edf9f9`, and engine `9254729cda81dc7eae88d9e4057c319bd53feb4d`. The script builds from a local archive of the checked-out core commit to isolate the stock ISS from pre-existing edits in the supplied checkout. The supplied engine checkout had edits in unrelated tutorials. The task did not modify either submodule. The build used RISC-V GCC 14.2.0, host GCC 13.3.0, CMake 3.28.3, and Python 3.12.

From the project root, with the GVSoC checkout and its submodules initialized, use a little-endian host with the GVSoC build prerequisites and Python dependencies installed. The script adds the checkout's `.venv/bin` and `riscv/bin` to PATH and also accepts dependencies from the calling environment.

```bash
GVSOC_ROOT="$HOME/UREKA/gvsoc" bash mvma/run.sh
python3 mvma/verify.py  # Recheck the saved traces without rebuilding
```

### Issues and follow-up

The row schedule is a functional timing model. Its 64-cycle latency represents the configured event schedule. The two runs exercise the same signed operand fixture and validate both sides of the RAM comparison. The MMIO rejection and arithmetic overflow paths were outside the exercised scenarios.
