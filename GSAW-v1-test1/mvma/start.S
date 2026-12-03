.section .text.start
.global _start
_start:
    la sp, __stack_top
    la t0, trap
    csrw mtvec, t0
    call main
    beqz a0, success
.balign 4
trap:
    li a1, 0x20023
    j finish
success:
    li a1, 0x20026
finish:
    li a0, 0x18
    .balign 16
    slli zero, zero, 0x1f
    ebreak
    srai zero, zero, 7
1:  j 1b
