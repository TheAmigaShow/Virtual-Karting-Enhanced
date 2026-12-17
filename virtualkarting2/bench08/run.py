import subprocess,os,sys,shutil
from pathlib import Path
V=Path('../virtualkarting')
D=Path('bench08/tmp')
D.mkdir(exist_ok=True)
def edit(name,a,b):
 p=D/(name+'.s')
 s=(p if p.exists() else Path('native')/p.name).read_text()
 assert s.count(a)==1,a
 p.write_text(s.replace(a,b))
for p in D.glob('*.s'):p.unlink()
s=Path('native/AGA.s').read_text()
s=s[:s.index('        bsr relocate_assets')]+'        bsr measure08\n'+s[s.index('.close:'):]+'''\n        include 'bench08/time.s'
'''
(D/'AGA.s').write_text(s)
edit('AGA',"include 'aga_display.s'","include 'bench08/tmp/aga_display.s'")
edit('aga_low','        tst.b engine+$7957','        tst.b bench_direct\n        beq .materialize\n        tst.b engine+$7957')
edit('aga_frame','        tst.b engine+$7957','        tst.b bench_direct\n        beq .chunky_hud\n        tst.b engine+$7957')
edit('aga_frame','        btst #0,d6','        tst.b bench_sky\n        beq .sample_sky\n        btst #0,d6')
shutil.copyfile('aga_display.s',D/'aga_display.s')
edit('aga_display','        tst.b engine+$7957','        tst.b bench_direct\n        beq .full\n        tst.b engine+$7957')
orig=Path('native/aga_span_low.s').read_text()
(D/'aga_span_low.s').write_text('vk_span_low:\n        tst.b bench_ground\n        beq old_span\n'+orig.replace('vk_span_low','new_span')+'\n'+orig.replace('vk_span_low','old_span').replace('VK2_LOW_BFEXT','UNDEFINED_08'))
name='VK2-Timing08'
subprocess.run([str(V/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-DSTARTUP_FLYOVER=1','-DAGA_DIRECT_LOW=1','-DVK2_LOW_BFEXT=1','-DVK2_SKY_PAIR=1','-Fhunkexe','-kick1hunks','-I'+str(D),'-Inative','-I../virtualkarting/prototype/include','-I../virtualkarting/prototype','-I../virtualkarting/vendor/kalms-c2p','-o','build/'+name,str(D/'AGA.s')],check=True)
target=Path('emulation/dh0')/name/'timing.bin'
target.unlink(missing_ok=True)
env=dict(os.environ,VK_CAPTURE_SECONDS='55',VK_EARLY_RETURN='1',VK_TEST_FOLDER=name)
subprocess.run([sys.executable,'tools/run_aros_display.py',name,'AGA.fs-uae'],env=env,check=True)
assert target.stat().st_size==3841*4
shutil.copyfile(target,Path('bench08')/(sys.argv[1]+'.bin'))
