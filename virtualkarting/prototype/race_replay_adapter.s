; Embedded diagnostic records contain relative sprite pointers, fixed up once.
        section code,code
race_relocate:
        movem.l d2-d7/a2-a6,-(sp)
        lea race_records,a3
        move.w #RACE_COUNT-1,d7
.record:
        lea RACE_ASSETS(a3),a0
        move.l a0,d0
        lea RACE_HEADS(a3),a1
        moveq #7,d1
.head:
        add.l d0,(a1)+
        dbra d1,.head
        lea RACE_PAIRS(a3),a1
        moveq #2,d1
.pair:
        add.l d0,(a1)+
        add.l d0,(a1)+
        lea 12(a1),a1
        dbra d1,.pair
        lea RACE_OBJECTS(a3),a1
        move.l (a1)+,d1
        beq .no_objects
        subq.l #1,d1
        move.l #race_object_images,d0
.object:
        add.l d0,(a1)
        adda.l #84,a1
        dbra d1,.object
.no_objects:
        adda.l #RACE_STRIDE,a3
        dbra d7,.record
        movem.l (sp)+,d2-d7/a2-a6
        rts
race_render:
        movem.l d2-d7/a2-a6,-(sp)
        lea race_records,a3
        move.l frame_number(pc),d0
        mulu.l #RACE_STRIDE,d0
        adda.l d0,a3
        lea race_config,a0
        move.l a3,(a0)+
        move.l #race_trig,(a0)+
        move.l #race_texture,(a0)+
        lea 20(a3),a1
        move.l a1,(a0)+
        move.l #chunky,(a0)+
        move.l #race_track_lut,(a0)+
        lea RACE_HEADS(a3),a1
        move.l a1,(a0)+
        move.l #hud_lut,(a0)+
        lea RACE_PAIRS(a3),a1
        move.l a1,(a0)+
        move.l #cockpit_lut,(a0)+
        lea RACE_OBJECTS(a3),a1
        move.l (a1)+,(a0)+
        move.l a1,(a0)+
        lea race_config,a0
        bsr race_frame1x1
        movem.l (sp)+,d2-d7/a2-a6
        rts
