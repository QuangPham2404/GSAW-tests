#!/usr/bin/env bash
set -euo pipefail
project=$(cd -- "$(dirname -- "$0")" && pwd)
framework=$(cd -- "${GVSOC_ROOT:-$HOME/UREKA/gvsoc}" && pwd)
work=$project/build
evidence=$project/evidence/task2
mkdir -p "$work/core" "$evidence"
export PATH="$framework/.venv/bin:$framework/riscv/bin:$work/install/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
export CCACHE_DIR="$work/ccache"

# Isolate the stock CPU model from local changes to the simulator's core submodule.
git -C "$framework/core" archive HEAD | tar -x -C "$work/core"
modules="$framework/engine/python;$work/core/models;$framework/pulp;$framework/pulp/targets;$framework/gvrun/python;$framework/config_tree"
{
    for repo in "$framework" "$framework/core" "$framework/engine"; do
        git -C "$repo" log -1 --format='%H %s'
    done
    riscv64-unknown-elf-gcc --version | sed -n '1p'
    make -C "$framework" build TARGETS=mvma_soc MODULES="$project" GVSOC_MODULES="$modules" \
        BUILDDIR="$work/framework" INSTALLDIR="$work/install" CMAKE_FLAGS="-j ${JOBS:-8}"
    for test in normal fault; do
        flags=()
        if [[ $test == fault ]]; then flags=(-DINJECT_READBACK_FAULT); fi
        riscv64-unknown-elf-gcc -march=rv64im_zicsr -mabi=lp64 -O2 -g -ffreestanding \
            -Wall -Wextra -Werror -nostdlib -nostartfiles -mno-relax -Wl,--build-id=none \
            -T "$project/link.ld" "${flags[@]}" "$project/start.S" "$project/main.c" -o "$work/$test.elf"
        echo "Built $test firmware"
    done
} > "$work/build.log" 2>&1
{
    sed -n '1,4p' "$work/build.log"
    grep -E 'Built target (platform_tree_mvma_soc|gvsoc_launcher_debug|gen_mvma_cpp_.*_debug)$' "$work/build.log"
    tail -n 2 "$work/build.log"
} > "$evidence/build-summary.log"

cd "$work"
for test in normal fault; do
    mkdir -p "$work/$test"
    status=0
    timeout 60s "$work/install/bin/gvrun" --target-dir="$project" --target=mvma_soc \
        --work-dir="$work/$test" --parameter binary="$work/$test.elf" run \
        --trace='/cpu/lsu$' --trace='/mvma/trace$' --trace='/bus/trace$' --trace='/ram/trace$' --trace-level=debug \
        > "$work/$test/console.raw" 2>&1 || status=$?
    sed -E $'s/\x1b\[[0-9;]*m//g; s/[[:blank:]]+$//' "$work/$test/console.raw" > "$work/$test/console.log"
    echo "gvrun exit=$status" >> "$work/$test/console.log"
    # The fault firmware explicitly requests an unsuccessful semihost exit.
    if [[ $test == normal && $status != 0 || $test == fault && $status != 1 ]]; then
        tail -n 15 "$work/$test/console.log" >&2
        exit 1
    fi
    gzip -n -c "$work/$test/console.log" > "$evidence/$test.log.gz"
done
python3 "$project/verify.py" --write-reference | tee "$evidence/verification.log"
