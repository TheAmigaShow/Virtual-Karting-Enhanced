from pathlib import Path
p=Path('../virtualkarting/work/track-stream/prototype/session_settings.s')
s=p.read_text()
def splice(a,b,t):
 global s
 s=s[:s.index(a)]+t+s[s.index(b,s.index(a)):]
splice('; Versioned','        section code,code','''; VK2S v1. 88 bytes with 5 options, 12 best laps, checksum and reserved zero.
; Two alternating local files. No DOS calls in gameplay.
''')
s=s.replace('        bsr settings_defaults','        move.l #999999,d0\n        lea best_times,a0\n        moveq #11,d1\n.init:\n        move.l d0,(a0)+\n        dbra d1,.init')
splice('settings_defaults:','settings_remember:','''settings_capture:
        lea settings_buffer+12,a0
        move.l track_choice,(a0)+
        move.l kart_class,(a0)+
        moveq #0,d0
        move.b resolution_requested,d0
        move.l d0,(a0)+
        move.b mip_enabled,d0
        move.l d0,(a0)+
        move.b sound_choice,d0
        move.l d0,(a0)+
        lea best_times,a1
        moveq #11,d0
.copy:
        move.l (a1)+,(a0)+
        dbra d0,.copy
        rts
''')
splice('        cmp.l #2,settings_buffer','        moveq #1,d0\n.done:','''        cmp.l #5,settings_buffer+12
        bhi .done
        cmp.l #1,settings_buffer+16
        bhi .done
        cmp.l #1,settings_buffer+20
        bhi .done
        cmp.l #2,settings_buffer+24
        bhi .done
        cmp.l #6,settings_buffer+28
        bhi .done
        lea settings_buffer+32,a0
        moveq #11,d1
.times:
        tst.l (a0)
        beq .done
        cmp.l #999999,(a0)+
        bhi .done
        dbra d1,.times
''')
splice('        move.l (a0)+,session_track','.next:','''        move.l (a0)+,track_choice
        move.l (a0)+,kart_class
        move.l (a0)+,d0
        move.b d0,resolution_requested
        move.l (a0)+,d0
        move.b d0,mip_enabled
        move.l (a0)+,d0
        move.b d0,sound_choice
        lea best_times,a1
        moveq #11,d0
.restore:
        move.l (a0)+,(a1)+
        dbra d0,.restore
        bsr settings_remember
''')
splice("        dc.b 'VKSG'",'settings_names:',"""        dc.b 'V2SV'
        dc.l settings_init,settings_load,settings_save,best_times,settings_status
        dc.l settings_generation,settings_slot,settings_buffer,sound_choice
""")
s=s.replace('settings_buffer+36','settings_buffer+84').replace('settings_buffer+32,d0','settings_buffer+80,d0').replace('d0,settings_buffer+32','d0,settings_buffer+80').replace('#41,d3','#89,d3').replace('#40,d5','#88,d5').replace('#40,d3','#88,d3').replace('moveq #7,d1','moveq #19,d1').replace('moveq #4,d0','moveq #16,d0').replace("'VKST'","'VK2S'").replace('vk-settings.','VK2-Profile.').replace('Virtual Karting: settings','Virtual Karting II settings and lap records').replace('ds.l 5','ds.l 17').replace('ds.b 42','ds.b 90\n        even')
s=s.replace('        section settings_workspace,bss','''best_times:
        dcb.l 12,999999
        section settings_workspace,bss''')
Path('native/save.s').write_text(s)
