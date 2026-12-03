"""Verify both captured runs using an independent Python reference and ordered traces."""
import argparse
import gzip
import itertools
import json
from pathlib import Path
import re

EVIDENCE = Path(__file__).with_name("evidence") / "task2"
DIM = 128
A = tuple(tuple((17 * r + 13 * c + r * c) % 131 - 65 for c in range(DIM))
          for r in range(DIM))
X = tuple((7 * c + 3) % 137 - 68 for c in range(DIM))
Y = tuple(sum(a * x for a, x in zip(row, X, strict=True)) for row in A)
BASE = 0x20000000
RAM = 0x80000
COMMAND = DIM * DIM + DIM
STATUS = COMMAND + 1
RESULT = STATUS + 1
TRACE = re.compile(r"(\d+):\s+(-?\d+): \[(\S+)\s*\] (.*)")
ACCESS = re.compile(
    r"(?:Data request \(addr|Received IO req \(offset|Memory access \(offset)"
    r": (0x[0-9a-f]+), size: (0x[0-9a-f]+), is_write: ([01])"
)


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def verify(test, fault):
    with gzip.open(EVIDENCE / f"{test}.log.gz", "rt") as log:
        lines = log.read().splitlines()
    events = []
    for line_no, line in enumerate(lines):
        match = TRACE.fullmatch(line)
        if match:
            time, cycle, channel, message = match.groups()
            events.append((line_no, int(time), int(cycle), channel, message))

    def check(condition, message):
        require(condition, f"{test}: {message}")

    accelerator = [event for event in events if event[3] == "/mvma/trace"]
    accelerator = [event for event in accelerator if event[4].startswith(
        ("matrix ", "vector ", "start", "status ", "mac ", "row ", "complete", "result ", "overflow")
    )]
    expected = [f"matrix row={r} col={c} value={A[r][c]}"
                for r, c in itertools.product(range(DIM), repeat=2)]
    expected += [f"vector index={c} value={value}" for c, value in enumerate(X)]
    expected += ["start"]
    for r in range(DIM):
        products = [a * x for a, x in zip(A[r], X, strict=True)]
        expected += [f"mac row={r} col={c} product={product} sum={total}"
                     for c, (product, total) in enumerate(zip(products, itertools.accumulate(products)))]
        expected += [f"row index={r} value={Y[r]}"]
    expected += ["complete", "status value=2"]
    expected += [f"result index={r} value={value}" for r, value in enumerate(Y)]
    checked = [event for event in accelerator if event[4] != "status value=1"]
    check(len(checked) == len(expected),
          f"expected {len(expected)} accelerator events, got {len(checked)}")
    for event, message in zip(checked, expected, strict=True):
        check(event[4] == message, f"line {event[0] + 1}: expected {message}, got {event[4]}")

    start = checked[COMMAND]
    complete = checked[-DIM - 2]
    busy = [event for event in accelerator if event[4] == "status value=1"]
    check(busy and all(start[0] < event[0] < complete[0] for event in busy),
          "expected BUSY polling between start and completion")
    for r in range(DIM):
        first_mac = COMMAND + 1 + r * (DIM + 1)
        cycle = start[2] + 16 * (r + 1)
        for event in checked[first_mac:first_mac + DIM + 1]:
            check(event[2] == cycle and event[1] - start[1] == (cycle - start[2]) * 10_000,
                  f"unexpected timing for {event[4]}")
    check(complete[1:3] == checked[-DIM - 3][1:3],
          "completion must coincide with final row")

    # Match each CPU request to the router and then to its destination in trace order.
    transactions = []
    ports = {"/cpu/lsu": "cpu", "/bus/trace": "bus", "/ram/trace": "ram"}
    for line_no, _, _, channel, message in events:
        match = ACCESS.match(message)
        if channel not in ports or not match:
            continue
        address, size, write = (int(match[1], 16), int(match[2], 16), int(match[3]))
        if BASE <= address < BASE + 4 * (RESULT + DIM) or RAM <= address < RAM + 4 * DIM:
            transactions.append((line_no, ports[channel], address, size, write))

    relevant_mmio = [
        event for event in accelerator if event[4].startswith(("matrix ", "vector ", "start", "status ", "result "))
    ]
    wanted = [(BASE + 4 * word, 1) for word in range(COMMAND + 1)]
    wanted += [(BASE + 4 * STATUS, 0)] * (len(busy) + 1)
    wanted += [(BASE + 4 * (RESULT + row), 0) for row in range(DIM)]
    memory = [(RAM + 4 * row, 1) for row in range(DIM)]
    if fault:
        memory += [(RAM + 8, 1)]
    memory += [(RAM + 4 * row, 0) for row in range(DIM)]
    expected_access = []
    for address, write in wanted + memory:
        channels = ("cpu", "bus", "ram") if address < BASE else ("cpu", "bus")
        expected_access.extend((channel, address, 4, write) for channel in channels)
    check([event[1:] for event in transactions] == expected_access,
          "CPU, router and RAM transactions differ from the expected addresses or order")
    check(len(relevant_mmio) == len(wanted), "MMIO endpoint count differs from request count")
    for i, endpoint in enumerate(relevant_mmio):
        router_line = transactions[2 * i + 1][0]
        next_cpu_line = transactions[2 * i + 2][0]
        check(router_line < endpoint[0] < next_cpu_line, f"MMIO endpoint out of order: {endpoint[4]}")

    def vector_line(label, values):
        return label + " " + " ".join(map(str, values))

    printed_output = vector_line("MVMA output", Y)
    printed_readback = vector_line("RAM readback", (*Y[:2], 0, *Y[3:]) if fault else Y)
    outcome = "FAIL: RAM readback mismatch" if fault else "SUCCESS: RAM readback matches MVMA output"
    cpu_lines = [(i, line) for i, line in enumerate(lines)
                 if line.startswith(("MVMA output", "RAM readback", "SUCCESS:", "FAIL:"))]
    check([line for _, line in cpu_lines] == [printed_output, printed_readback, outcome],
          f"unexpected firmware output: {cpu_lines}")
    check(relevant_mmio[-1][0] < cpu_lines[0][0] < transactions[2 * len(wanted)][0],
          "firmware output must follow MMIO retrieval and precede RAM stores")
    check(transactions[-1][0] < cpu_lines[1][0], "readback printed before last RAM load")
    check(lines[-1] == f"gvrun exit={int(fault)}", "unexpected simulator exit")
    print(f"{test}: {DIM * DIM} matrix writes, {DIM} vector writes, {len(busy)} BUSY polls, "
          f"{DIM * DIM} MAC steps, {DIM} completed rows, {DIM} result reads, "
          f"{DIM + int(fault)} RAM writes and {DIM} RAM reads verified")
    print(f"{test}: cycle {start[2]} to {complete[2]}, latency {complete[2] - start[2]} cycles, "
          f"exit {int(fault)}, {outcome}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-reference", action="store_true",
                        help="save the independently calculated operands and result")
    args = parser.parse_args()
    reference = {"matrix": [list(row) for row in A], "vector": list(X), "result": list(Y)}
    reference_path = EVIDENCE / "reference.json"
    if args.write_reference:
        reference_path.write_text(json.dumps(reference, separators=(",", ":")) + "\n")
    require(json.loads(reference_path.read_text()) == reference,
            "saved reference differs from the independent calculation")
    require(Y[2] != 0, "zero overwrite must change result element 2")
    print(f"Independent reference verified for {DIM} rows, result[2]={Y[2]}")
    verify("normal", fault=False)
    verify("fault", fault=True)
