from pathlib import Path
import struct,json
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];u,b=load_hunks(R/'build/rtg_transition.hunk')
begin,finish,pending,phase,dirty,gfx,screen,black=struct.unpack('>8I',u.mem_read(b[0],32));G=0x300000;events=[]
def put(a,v):u.mem_write(a,struct.pack('>I',v))
def hook(u,pc,size,data):
 if pc==G-882:events.append('black' if u.reg_read(UC_M68K_REG_A1)==black else 'palette')
 elif pc==G-228:events.append('waitblit')
 else:events.append('vblank')
 sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,struct.unpack('>I',u.mem_read(sp,4))[0]);u.reg_write(UC_M68K_REG_A7,sp+4)
for pc in [G-882,G-228,G-270]:u.hook_add(UC_HOOK_CODE,hook,begin=pc,end=pc)
def call(fn):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3e0000);put(0x3e0000,0x3f0000);u.emu_start(fn,0x3f0000,count=100000);assert u.reg_read(UC_M68K_REG_PC)==0x3f0000
put(gfx,G);put(screen,0x310000);put(pending,0x200000);put(phase,6)
u.mem_write(0x200000,struct.pack('>770I',0x1000000,*([0x77777777]*768),0))
reports=[]
for name,changed,phasevalue in [('initial title',False,6),('same title',False,6),('palette change',True,6),('enter race',False,3),('steady race',False,3),('race to menu',False,0)]:
 events.clear();put(phase,phasevalue)
 if changed:put(0x200004,0x12121212)
 call(begin);events.append('upload');call(finish)
 want=['upload'] if name in ['same title','steady race'] else ['black','vblank','upload','waitblit','vblank','palette']
 assert events==want,(name,events)
 reports.append(dict(case=name,events=list(events),passed=True))
(R/'analysis/rtg-transition-verification.json').write_text(json.dumps(reports,indent=2)+'\n');print('Palette/pixel ordering and zero-wait steady gameplay PASS')
