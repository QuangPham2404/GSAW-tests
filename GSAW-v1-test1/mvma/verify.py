"""Verify both captured runs using an independent Python reference and ordered traces."""
import itertools
from pathlib import Path
import re

EVIDENCE = Path(__file__).with_name("evidence")
A = ((1, -2, 3, 4), (-5, 6, 0, 2), (7, 1, -3, 0), (0, -4, 2, -6))
X = (2, -3, 4, -1)
Y = tuple(sum(a * x for a, x in zip(row, X, strict=True)) for row in A)
DIM = len(X)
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
    lines = (EVIDENCE / f"{test}.log").read_text().splitlines()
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
    actual = [event[4] for event in accelerator if event[4] != "status value=1"]
    check(actual == expected, f"accelerator sequence differs from reference: {actual}")

    def find_event(message):
        return next(event for event in accelerator if event[4] == message)

    start = find_event("start")
    complete = find_event("complete")
    busy = [event for event in accelerator if event[4] == "status value=1"]
    check(busy and all(start[0] < event[0] < complete[0] for event in busy),
          "expected BUSY polling between start and completion")
    for r, value in enumerate(Y):
        row = find_event(f"row index={r} value={value}")
        check(row[2] - start[2] == 16 * (r + 1), f"unexpected row {r} cycle")
    check(complete[2] - start[2] == 64, "unexpected completion cycle")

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
    for i, endpoint in enumerate(relevant_mmio):
        router_line = transactions[2 * i + 1][0]
        next_cpu_line = transactions[2 * i + 2][0]
        check(router_line < endpoint[0] < next_cpu_line, f"MMIO endpoint out of order: {endpoint[4]}")

    def vector_line(label, values):
        return label + " " + " ".join(map(str, values))

    printed_output = vector_line("MVMA output", Y)
    printed_readback = vector_line("RAM readback", (*Y[:2], 0, Y[3]) if fault else Y)
    outcome = "FAIL: RAM readback mismatch" if fault else "SUCCESS: RAM readback matches MVMA output"
    cpu_lines = [(i, line) for i, line in enumerate(lines)
                 if line.startswith(("MVMA output", "RAM readback", "SUCCESS:", "FAIL:"))]
    check([line for _, line in cpu_lines] == [printed_output, printed_readback, outcome],
          f"unexpected firmware output: {cpu_lines}")
    check(relevant_mmio[-1][0] < cpu_lines[0][0] < transactions[2 * len(wanted)][0],
          "firmware output must follow MMIO retrieval and precede RAM stores")
    check(transactions[-1][0] < cpu_lines[1][0], "readback printed before last RAM load")
    check(lines[-1] == f"gvrun exit={int(fault)}", "unexpected simulator exit")
    print(f"{test}: 20 operand writes, {len(busy)} BUSY polls, 16 MAC steps, "
          f"4 result reads, {DIM + int(fault)} RAM writes and 4 RAM reads verified")
    print(f"{test}: cycle {start[2]} to {complete[2]}; {printed_output}; {printed_readback}; {outcome}")


if __name__ == "__main__":
    print(f"Independent reference: A={A}, x={X}, Ax={Y}")
    verify("normal", fault=False)
    verify("fault", fault=True)
