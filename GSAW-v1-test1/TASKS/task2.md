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

Status: COMPLETE

### Work and findings

The platform retains the RV64IM CPU, router, 1 MiB RAM, custom MVMA, and shared 100 MHz clock. The CPU generates and transfers signed operands in row-major order, writes START, polls status, then retrieves the result. It prints the result before writing it to RAM, reloads and prints the vector, and compares all elements on the normal path.

The accelerator uses the existing signed 32-bit operands, checked 64-bit accumulation, and checked narrowing to signed 32 bits. It schedules one row every 16 cycles, with all 128 MAC steps for that row sharing a timestamp. The firmware polling limit scales with the row schedule, and the console buffer accommodates all 128 signed 32-bit values on one line.

The operand fixture uses `A[r][c] = (17*r + 13*c + r*c) % 131 - 65` and `x[c] = (7*c + 3) % 137 - 68`. Every running sum has magnitude at most 565,760, and the reference produces 128 distinct outputs to help detect result reordering or aliasing.

| Region or register | Address of first through last 32-bit word | Access |
| --- | --- | --- |
| Matrix | `0x20000000–0x2000fffc` | 16,384 writes |
| Vector | `0x20010000–0x200101fc` | 128 writes |
| Command | `0x20010200` | Write 1 to start |
| Status | `0x20010204` | Read IDLE (0), BUSY (1), DONE (2) or ERROR (3) |
| Result | `0x20010208–0x20010404` | 128 reads after DONE |
| RAM result storage | `0x00080000–0x000801fc` | 128 stores and loads |

The router maps a `0x11000`-byte MVMA window from `0x20000000`. The model checks register and result RAM bounds at compile time.

### Verification

| Acceptance criterion | Observed evidence |
| --- | --- |
| GVSoC builds and runs | The target, debug launcher, accelerator model, and both RV64 firmware images built. The launcher returned 0 for normal and 1 for the fault run. [Build summary](../mvma/evidence/task2/build-summary.log) · [Verification log](../mvma/evidence/task2/verification.log) |
| All operands reach the MVMA | The verifier matched 16,384 matrix and 128 vector writes in each run by index, value, address, width, and order across the CPU, router, and MVMA traces. [Verifier](../mvma/verify.py) |
| The MVMA produces all 128 reference results | The verifier checked 16,384 products and running sums, 128 completed rows, and 128 MMIO result reads against the independent Python calculation in each run. The first, third, and last result values were 4200, 523, and −19493. [Reference](../mvma/evidence/task2/reference.json) · [Verification log](../mvma/evidence/task2/verification.log) |
| CPU retrieval, printing, and RAM round trip | The verifier checked that all result reads followed DONE and preceded the printed output. It matched CPU, router, and RAM events for all 128 stores and 128 loads and checked that the readback line contained all 128 values and followed the final RAM load. [Normal trace and console log](../mvma/evidence/task2/normal.log.gz) |
| Normal success | Every readback value matched its accelerator result, the CPU printed the success message, and the simulator exited 0. [Normal trace and console log](../mvma/evidence/task2/normal.log.gz) |
| Fault detection | The fault firmware issued an extra store to `0x80008` after the 128 result stores. The readback at index 2 changed from 523 to 0 and the other 127 entries matched. The CPU printed the mismatch message, omitted success, and exited 1. [Fault trace and console log](../mvma/evidence/task2/fault.log.gz) |
| Trace coverage and timing | Inspected the operand boundary, START, first and last rows, DONE, final result read, and fault store. The verifier checked 256 BUSY polls, all MAC and row timestamps at 16-cycle intervals, and completion at the final row in each run. The measured accelerator interval was cycle 265110 to 267158, or 2,048 cycles (20.48 µs at 100 MHz). [Verification log](../mvma/evidence/task2/verification.log) |
| Reproduction | The runner builds both firmware variants, captures CPU LSU, router, RAM, and MVMA debug traces, checks the exit statuses, and invokes the verifier. The verifier can also recheck the committed logs independently. [Runner](../mvma/run.sh) · [Verifier](../mvma/verify.py) |

### Artifacts

- [MVMA source](../mvma/) contains the updated MMIO definitions, GVSoC platform and accelerator, firmware, runner, and verifier.
- [Task 2 evidence](../mvma/evidence/task2/) contains complete normalized console and trace captures in gzip format, the build summary, the independent mathematical reference, and the verification log.
- The full build transcript, ELF files, generated configuration, and raw console captures are local generated files under the ignored `mvma/build/` directory.
- [Task 1](task1.md) and its evidence remain at their original paths. The complete 4×4 implementation and its matching utilities are available at Git revision `f4d4dd40d02fb69fd4cd11c1cec89bfa38e080fc`.

The runs used GVSoC `d66f7587c4b7709ffcc805c960acc18f994614be`, core `6ea97f10fc7142b1a7891261b8e916e172edf9f9`, and engine `9254729cda81dc7eae88d9e4057c319bd53feb4d`, with RISC-V GCC 14.2.0, host GCC 13.3.0, CMake 3.28.3, and Python 3.12. As in Task 1, the runner archives the checked-out core revision into the local build directory to isolate the stock CPU model from checkout edits. The engine checkout had pre-existing tutorial edits.

Run from the project root on a little-endian host with the GVSoC submodules and build prerequisites installed.

```bash
GVSOC_ROOT="$HOME/UREKA/gvsoc" bash mvma/run.sh
python3 mvma/verify.py
gzip -dc mvma/evidence/task2/fault.log.gz | less
```

### Issues and follow-up

The reported latency measures the configured row-event schedule. The normal and fault runs cover the full signed fixture and both outcomes of the RAM comparison. MMIO rejection and arithmetic overflow paths remain outside the tested scenarios.
