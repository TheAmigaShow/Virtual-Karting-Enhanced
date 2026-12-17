"""Build diagnostic-only input replay variants; production source stays untouched."""
import hashlib,json,shutil,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
folder=R/'work/driven-race-test/prototype';folder.mkdir(parents=True,exist_ok=True)
shutil.copytree(R/'prototype',folder,dirs_exist_ok=True)
p=folder/'live_race_adapter.s';text=p.read_text()
needle='.race_tick:\n        endif\n        lea live_context,a0'
assert text.count(needle)==1
text=text.replace(needle,'.race_tick:\n        endif\n        bsr test_replay_input\n        lea live_context,a0')
text+='''
; Diagnostic-only: replace held keys once per simulation tick. Nothing else.
        section code,code
test_replay_input:
        movem.l d0/a0,-(sp)
        cmp.l #150,snapshot_main+$9460
        bne .next
        clr.l test_replay_offset
.next:
        move.l test_replay_offset,d0
        cmp.l #test_replay_end-test_replay_data,d0
        bhs .ended
        lea test_replay_data,a0
        move.l (a0,d0.l),live_frame_keys
        addq.l #4,test_replay_offset
        bra .done
.ended:
        clr.l live_frame_keys
.done:
        movem.l (sp)+,d0/a0
        rts
        section test_replay,data
test_replay_offset: dc.l 0
test_replay_data: incbin 'tests/fixtures/driving/track0-125cc.keys'
test_replay_end:
        even
'''
p.write_text(text)
proof=[]
for mode in ['AGA','RTG']:
 name='VK-RaceTest-'+mode
 subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-kick1hunks',
  '-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1',
  '-I'+str(folder),'-Iprototype/include','-Ivendor/kalms-c2p',
  '-o','build/'+name,str(folder/f'vk_live_{mode.lower()}.s')],cwd=R,check=True)
 proof.append(dict(backend=mode,binary=name,sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),
  production_sha256=hashlib.sha256((R/'build'/('VK-Music-'+mode)).read_bytes()).hexdigest()))
(R/'analysis/driven-native-build.json').write_text(json.dumps(dict(builds=proof,
 input_sha256=hashlib.sha256((R/'tests/fixtures/driving/track0-125cc.keys').read_bytes()).hexdigest(),
 scope='diagnostic input injection only, no physics, clock, renderer, audio or record changes'),indent=2)+'\n')
print(proof)
