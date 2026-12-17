"""Diagnostic-only deterministic collision inputs; production source untouched."""
from pathlib import Path
import shutil,subprocess
R=Path(__file__).resolve().parents[1];folder=R/'work/collision-native/prototype';folder.mkdir(parents=True,exist_ok=True)
shutil.copytree(R/'prototype',folder,dirs_exist_ok=True)
p=folder/'live_race_adapter.s';s=p.read_text();needle='.race_tick:\n        endif\n        lea live_context,a0';assert s.count(needle)==1
s=s.replace(needle,'.race_tick:\n        endif\n        bsr collision_test_input\n        lea live_context,a0')
s+='''
        section code,code
collision_test_input:
        movem.l d0/a0,-(sp)
        move.l collision_test_tick,d0
        addq.l #1,collision_test_tick
        cmp.l #600,d0
        blt .ready
        clr.l collision_test_tick
        moveq #0,d0
.ready:
        lsl.l #2,d0
        lea collision_test_keys,a0
        move.l (a0,d0.l),live_frame_keys
        movem.l (sp)+,d0/a0
        rts
        section collision_test_data,data
collision_test_tick: dc.l 0
collision_test_keys: incbin 'work/collision-native/keys.bin'
''';p.write_text(s)
(R/'work/collision-native/keys.bin').write_bytes(b''.join(bytes([255,0,255 if 300<=i<450 else 0,255 if 450<=i<600 else 0]) for i in range(600)))
for mode in ['AGA','RTG']:
 subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-DPERF_PROFILE=1',*(['-DAGA_DIRECT_LOW=1'] if mode=='AGA' else []),'-Fhunkexe','-kick1hunks','-I'+str(folder),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/VK-CollisionProbe-'+mode,str(folder/('vk_live_'+mode.lower()+'.s'))],cwd=R,check=True)
