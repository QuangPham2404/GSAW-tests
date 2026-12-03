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
    char line[80];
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
    static const int32_t matrix[MVMA_DIM][MVMA_DIM] = {
        {1, -2, 3, 4}, {-5, 6, 0, 2}, {7, 1, -3, 0}, {0, -4, 2, -6}
    };
    static const int32_t vector[MVMA_DIM] = {2, -3, 4, -1};
    int32_t output[MVMA_DIM], readback[MVMA_DIM];

    for (unsigned row = 0; row < MVMA_DIM; ++row)
        for (unsigned col = 0; col < MVMA_DIM; ++col)
            mvma[MATRIX + row * MVMA_DIM + col] = matrix[row][col];
    for (unsigned i = 0; i < MVMA_DIM; ++i)
        mvma[VECTOR + i] = vector[i];
    mvma[COMMAND] = 1;

    for (unsigned poll = 0; poll < 256; ++poll)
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
