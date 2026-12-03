#ifndef MVMA_REGS_H
#define MVMA_REGS_H

#define MVMA_BASE 0x20000000
#define MVMA_WINDOW 0x1000
#define RESULT_RAM 0x80000
#define RAM_SIZE 0x100000
#define MVMA_DIM 4

// Word offsets from MVMA_BASE. Each register is 32 bits.
enum {
    MATRIX = 0,
    VECTOR = MATRIX + MVMA_DIM * MVMA_DIM,
    COMMAND = VECTOR + MVMA_DIM,
    STATUS,
    RESULT
};
enum { IDLE, BUSY, DONE, ERROR };

#endif
