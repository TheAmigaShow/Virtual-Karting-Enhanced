; C ABI: exact signed (a*b)/denominator, 64-bit intermediate, 32-bit quotient.
; Callers ensure nonzero denominator and representable quotient.
        section code,code
rtg_muldiv:
        move.l d2,-(sp)
        move.l 8(sp),d0
        move.l 12(sp),d1
        move.l 16(sp),d2
        muls.l d1,d1:d0
        divs.l d2,d1:d0
        move.l (sp)+,d2
        rts
