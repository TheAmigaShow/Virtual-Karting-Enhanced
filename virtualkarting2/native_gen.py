from physics import Player
import overlays,struct
from pathlib import Path
V=Path('../virtualkarting')
A=V/'prototype'
N=Path('native')
def source(name):return (A/(name+'.s')).read_text()
def emit(name,s):(N/(name+'.s')).write_text(s)
def cut(s,a,b,sub=''):
 i=s.index(a);return s[:i]+sub+s[s.index(b,i):]
# Replay startup at two load addresses to include runtime-created pointers.
old=overlays.load_hunks
def setup(delta):
 def loader(path,**kw):
  if path.name=='VK2':return old(path,start=65536+delta,memory_size=0x900000)
  return old(path,**kw)
 overlays.load_hunks=loader
 g=Player()
 u,b=g.u,g.b
 u.mem_write(b[12],Path('original/VirtualKarting2AGACD/data/VK2_Tracksdisk1/MP1').read_bytes())
 g.flag(0x7956,True);g.flag(0x7960,False);g.flag(0x1568,False)
 u.mem_write(b[21]+0x78c,b'\0')
 return bytes(u.mem_read(g.m,0x1d8000)),b
data,b=setup(0)
other,_=setup(0x400000)
data=bytearray(data)
fix={}
for i,(a,z) in enumerate(zip(data,other)):
 if a==z:continue
 j=i-1
 assert z-a==64 and j%2==0,(hex(j),a,z)
 ptr=int.from_bytes(data[j:j+4],'big')
 assert 65536<=ptr<0x1e8000,(hex(j),hex(ptr))
 fix[j]='engine+$%x'%(ptr-65536)
for j in range(0,91506,2):
 v=int.from_bytes(data[j:j+4],'big')
 if 0xdff000<=v<0xe00000 and j not in fix:fix[j]='custom_shadow+$%x'%(v-0xdff000)
# Let the original collision branch run, then stop before the old interrupt handler.
for addr,target in [(0xceaa,'impact'),(0xc83a,'bestlap'),(0xd6d6,'hazard')]:
 assert fix[addr+2]=='custom_shadow+$9a'
 data[addr:addr+2]=bytes.fromhex('4ef9')
 fix[addr+2]=target
for j in [0xcabe,0xceb0,0x6746,0x5e3a]:
 data[j:j+2]=b'\x4e\x75'
j=0x15a4e
data[j:j+2]=b'\x4e\xf9'
fix[j+2]='capture_part'
# Put contiguous snapshot in its own Amiga hunk.
Path('build/engine.bin').write_bytes(data)
out=['        section engine_image,code','engine:']
last=0
for j,d in sorted(fix.items()):
 assert j>=last,(j,last)
 if j>last:out.append(f"        incbin 'build/engine.bin',{last},{j-last}")
 out.append('        dc.l '+d)
 last=j+4
out.append(f"        incbin 'build/engine.bin',{last},{len(data)-last}")
out+=['        section code,code']+[f'h{k} equ engine+${v-65536:x}' for k,v in enumerate(b)]
emit('engine','\n'.join(out)+'\n')
print(len(fix),'pointers')
inp=source('preview_input').replace('ifd NATIVE_SESSION','ifd VK_DRIVING_INPUT')
inp=inp.replace('        cmp.b #1,d1','''        cmp.b #$50,d1
        blo .music
        cmp.b #$55,d1
        bhi .music
        sub.b #$50,d1
        move.b d1,requested_track
        st restart_pending
        bra .next
.music:
        cmp.b #$37,d1
        bne .sound
        addq.b #1,sound_choice
        cmp.b #6,sound_choice
        blo .next
        clr.b sound_choice
        bra .next
.sound:
        cmp.b #$21,d1
        bne .restart
        cmp.b #5,sound_choice
        beq .mute
        move.b #5,sound_choice
        bra .next
.mute:
        move.b #6,sound_choice
        bra .next
.restart:
        cmp.b #$13,d1
        bne .mode
        st restart_pending
.mode:
        cmp.b #1,d1''',1)
inp=inp.replace('        cmp.b #$50,d1','''        cmp.b #$57,d1
        beq .filter
        cmp.b #$24,d1
        bne .track
.filter:
        addq.b #1,mip_enabled
        cmp.b #3,mip_enabled
        blo .notify
        clr.b mip_enabled
.notify:
        move.w #100,mip_notice_frames
        bra .next
.track:
        cmp.b #$50,d1''')
inp=inp.replace('\n.event:\n','''\n.event:
        cmp.b #$41,d1
        beq .accepted
        cmp.b #$13,d1
        bne .nonrestart
        cmp.l #3,session_phase
        beq .restart
        cmp.l #4,session_phase
        beq .restart
        bra .next
.nonrestart:
''',1)
emit('input',inp)
pair=source('live_race_adapter').split('        lea snapshot_h24,a3')[1].split('        lea live_frame_config,a0')[0]
pair=pair.replace('$616','$11be').replace('$67c','$1224').replace('        move.l d1,(a4)+','''        sub.l -8(a4),d0
        lsr.l #4,d0
        cmp.l d0,d4
        ble .rows_ok
        move.l d0,d4
.rows_ok:
        move.l d1,(a4)+''')
pair=pair.replace('live_pairs','pairs')
emit('pairs','        lea h25,a3'+pair+'        rts\n')
for name in ('sky_low','live_sky'):
 s=source(name)
 if name=='live_sky':s=s[s.index('live_sky_row:'):]
 s=s.replace('snapshot_main+$8494','engine+$c1b0').replace('snapshot_main+$84a4','engine+$c1c0').replace('move.l snapshot_main+$c2ae,a0','lea h7+$85000,a0').replace('add.l #119,d0','add.l #119,d0\n        add.l d0,d0')
 emit(name,s)
for mode in ['AGA','RTG']:
 if mode=='AGA':
  s=source('vk_display_integration').replace("        include 'build/race-layout.i'",'')
  s=cut(s,'        lea outputname(pc),a0','.close:')
  s=s.replace("include 'prototype/preview_input.s'","include 'input.s'")
  s='RACE_REPLAY equ 1\nLIVE_RACE equ 1\nVK_DRIVING_INPUT equ 1\n'+s
 else:
  s=source('vk_live_rtg').replace('DIRECT_AFFINE equ 1','')
  s=cut(s,'        bsr live_write_trace','        clr.l rtg_status')
  s=cut(s,'        lea modes_name,a0','        move.l a6,a1')
  s=s.replace("include 'preview_input.s'","include 'input.s'")
 s=s.replace("include 'live_race_adapter.s'","include 'bridge.s'").replace("        include 'build/live_snapshot.i'",'').replace("incbin 'build/","incbin '../virtualkarting/build/")
 s=s.replace('        bsr live_write_trace','').replace('DIRECT_SKY equ 1','')
 s=s.replace('start:\n',"start:\n        include 'entry.s'\n",1)
 s=s.replace('        bsr preview_input_open','        bsr preview_input_open\n        tst.b input_added\n        bne .input_ok\n        st quit_state\n.input_ok:')
 s=s.replace('        bsr live_clock_open','        bsr session_sound_open\n        bsr live_clock_open')
 s=s.replace('        bsr live_clock_close','        bsr session_sound_close\n        bsr live_clock_close')
 s=s.replace('        bsr session_sound_open','        bsr menu_start\n        bsr session_sound_open',1)
 if mode=='AGA':
  s=s.replace('        ifd NATIVE_SESSION\n        bsr session_apply_aga_palette\n        endif','        bsr session_apply_aga_palette')
  s=s.replace('        ifd NATIVE_SESSION\n        section code,code\nsession_apply_aga_palette:', '        ifd VK2_FILTER\n        section code,code\nsession_apply_aga_palette:')
  s=s.replace('        bsr set_planes','        bsr session_apply_aga_palette\n        bsr set_planes')
 else:
  s=s.replace('        ifd NATIVE_SESSION\n        bsr session_sound_update\n        ifnd RTG_VARIABLE','        ifd VK2_FILTER\n        ifnd RTG_VARIABLE')
 if mode=='AGA':
  s=s.replace('        bsr relocate_assets','        bsr relocate_assets\n        bsr settings_init\n        bsr settings_load')
  s=s.replace('        bsr live_clock_close\n        endif\n.close:', '        bsr live_clock_close\n        bsr collect_lap\n        bsr settings_save\n        endif\n.close:')
 else:
  s=s.replace('        bsr live_setup','        bsr live_setup\n        move.l dosbase,a6\n        bsr settings_init\n        bsr settings_load')
  s=s.replace('        clr.l rtg_status','        bsr collect_lap\n        bsr settings_save\n        clr.l rtg_status')
 s+="\n        include 'sound.s'\n"
 emit(mode,'VK2_FILTER equ 1\nDIRECT_SKY equ 1\n'+s)
import re
s=source('scaler1x1')
i=s.index('scale_1x1_topdown_mapped:')
body=s[i:]
body,count=re.subn(r'        dc.b \$2e,\$0b\n(L_\w+:)\n        dc.b \$26,\$05\n(L_\w+:)\n        dc.b \$48,\$43',r'''        move.l a3,d7
        swap d5
        swap d1
\1
        move.w d5,d3
\2''',body)
assert count==8,count
body,count=re.subn(r'        dc.b \$da,\$81\n(L_\w+:\n        dbra d7,\w+)',r'''        addx.l d1,d5
\1
        swap d1''',body)
assert count==8
emit('scaler1x1',s[:i]+body)
