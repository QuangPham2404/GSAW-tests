#include <stdint.h>

#include "mvma_regs.h"

static volatile int32_t *const mvma = (volatile int32_t *)MVMA_BASE;
static volatile int32_t *const ram = (volatile int32_t *)RESULT_RAM;

static void print(const char *text)
{
    register unsigned long operation asm("a0") = 4;
    register const char *argument asm("a1") = text;
    asm volatile(
        ".balign 16\nslli zero, zero, 0x1f\nebreak\nsrai zero, zero, 7"
        : "+r"(operation) : "r"(argument) : "memory");
}

static char *append_integer(char *out, int32_t value)
{
    uint32_t magnitude = (uint32_t)value;
    if (value < 0)
    {
        *out++ = '-';
        magnitude = 0u - magnitude;
    }
    char digits[10];
    unsigned count = 0;
    do
    {
        digits[count++] = '0' + magnitude % 10;
        magnitude /= 10;
    } while (magnitude);
    while (count)
        *out++ = digits[--count];
    return out;
}

static void print_vector(const char *label, const int32_t values[MVMA_DIM])
{
    // Allow the longest label, separator and signed int32 text for every entry.
    char line[sizeof("RAM readback\n") + MVMA_DIM * 12];
    char *out = line;
    while (*label)
        *out++ = *label++;
    for (unsigned i = 0; i < MVMA_DIM; ++i)
    {
        *out++ = ' ';
        out = append_integer(out, values[i]);
    }
    *out++ = '\n';
    *out = '\0';
    print(line);
}

int main(void)
{
    int32_t output[MVMA_DIM], readback[MVMA_DIM];

    // Deterministic signed operands. Each running sum has magnitude at most 128 * 65 * 68.
    for (unsigned row = 0; row < MVMA_DIM; ++row)
        for (unsigned col = 0; col < MVMA_DIM; ++col)
            mvma[MATRIX + row * MVMA_DIM + col] =
                (int32_t)((17 * row + 13 * col + row * col) % 131) - 65;
    for (unsigned i = 0; i < MVMA_DIM; ++i)
        mvma[VECTOR + i] = (int32_t)((7 * i + 3) % 137) - 68;
    mvma[COMMAND] = 1;

    for (unsigned poll = 0; poll <= MVMA_DIM * MVMA_ROW_CYCLES; ++poll)
    {
        int32_t status = mvma[STATUS];
        if (status == DONE)
        {
            for (unsigned i = 0; i < MVMA_DIM; ++i)
                output[i] = mvma[RESULT + i];
            print_vector("MVMA output", output);
            for (unsigned i = 0; i < MVMA_DIM; ++i)
                ram[i] = output[i];
#ifdef INJECT_READBACK_FAULT
            ram[2] = 0;
#endif
            for (unsigned i = 0; i < MVMA_DIM; ++i)
                readback[i] = ram[i];
            print_vector("RAM readback", readback);
            for (unsigned i = 0; i < MVMA_DIM; ++i)
            {
                if (readback[i] != output[i])
                {
                    print("FAIL: RAM readback mismatch\n");
                    return 1;
                }
            }
            print("SUCCESS: RAM readback matches MVMA output\n");
            return 0;
        }
        if (status != BUSY)
            break;
    }
    print("FAIL: MVMA did not complete\n");
    return 1;
}
