; Fixed-address CPU-test wrapper, NOT an Amiga executable.
BPLX equ 320
BPLY equ 200
BPLSIZE equ BPLX*BPLY/8
        section code,code
        dc.l c2p1x1_8_c5_030_init
        dc.l c2p1x1_8_c5_030
        include "normal/c2p1x1_8_c5_030.s"
