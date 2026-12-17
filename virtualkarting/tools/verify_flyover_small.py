"""Paired original-state/write guards, full scripts, skips and exact captured pixels."""
from pathlib import Path
import struct,json,hashlib
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
def sizes(p):
 b=p.read_bytes();n,f,l=struct.unpack_from('>3I',b,8);return [(x&0x3fffffff)*4 for x in struct.unpack_from('>'+str(l-f+1)+'I',b,20)]
class Game:
 def __init__(self,path,slots):
  self.u,self.b=load_hunks(path,memory_size=0x4000000,slot_sizes=slots);c=bytes(self.u.mem_read(self.b[0],80000))
  def tag(s,n):return struct.unpack_from('>'+str(n)+'I',c,c.index(s)+4)
  self.setup,self.render,self.keys,self.dst,self.frame,self.trace,self.due=tag(b'VKAP',7)
  self.active,self.tick,self.main,self.begin,self.chip,self.chipend,self.fastend=tag(b'VKFO',7)
  self.reset,_,_,_=tag(b'VKFR',4)
  self.phase,self.track,self.cls,self.event,self.load,self.prepare,self.palette=tag(b'VKSE',7)
  self.finish,self.software,clock,joy,self.h6,self.h8,self.h24,self.res=tag(b'VKFS',8)
  if b'VKRV' in c:
   legacy=tag(b'VKRV',4)[0];self.u.mem_write(legacy,b'\xff')
  self.orig=bytes(self.u.mem_read(self.software,2));self.put(self.phase,3)
  # External device input/timing disabled; simulation ticks are driven explicitly.
  self.u.mem_write(clock,b'\x4e\x75');self.u.mem_write(joy,b'\x4e\x75')
 def put(self,a,v):self.u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def call(self,pc):
  self.u.reg_write(UC_M68K_REG_SR,0x2000);self.u.reg_write(UC_M68K_REG_A7,0x3f00000);self.put(0x3f00000,0x3f10000)
  self.u.emu_start(pc,0x3f10000,count=18000000);assert self.u.reg_read(UC_M68K_REG_PC)==0x3f10000
 def state(self):return bytes(self.u.mem_read(self.chip,self.fastend-self.chip))
 def draw(self,real=False):
  self.u.mem_write(self.software,self.orig if real else b'\x4e\x75');self.put(self.due,0);self.call(self.render)
  return bytes(self.u.mem_read(self.dst,64000)) if real else b''
for backend in ['AGA','RTG']:
 paths=[R/f'build/VK-FS-{v}-{backend}' for v in ['old','new']];slots=[max(x) for x in zip(*(sizes(p) for p in paths))]
 for t in range(3):
  for cls in [0,1]:
   for mode in [0,1]:
    old,new=[Game(p,slots) for p in paths]
    assert old.main==new.main and old.tick==new.tick and old.software==new.software, [(k,hex(getattr(old,k)),hex(getattr(new,k))) for k in ["main","begin","tick","finish","software"]]
    for g in [old,new]:
     g.put(g.track,t);g.put(g.cls,cls)
     # Mode, view and manual follow the first four longs in session workspace.
     g.put(g.phase+16,mode);g.put(g.phase+20,cls);g.put(g.phase+24,mode)
     g.u.mem_write(g.res,bytes([cls]));g.call(g.load);g.call(g.reset)
    assert old.state()==new.state(),('initial',backend,t,cls,mode)
    excluded=[(new.chip,new.h24),(new.h6,new.h8)];bad=[]
    def guard(uc,k,a,n,v,data):
     if any(a<hi and a+n>lo for lo,hi in excluded):bad.append((a,n,uc.reg_read(UC_M68K_REG_PC)))
    hooks=[new.u.hook_add(UC_HOOK_MEM_WRITE,guard,begin=lo,end=hi-1) for lo,hi in excluded]
    for g in [old,new]:g.call(g.begin)
    n=0;images=[]
    while old.u.mem_read(old.active,1)!=b'\0':
     for g in [old,new]:g.call(g.tick)
     n+=1
     # Exercise original submission/render preparation at every camera tick.
     real=n in [1,50,750,1500]
     a=old.draw(real);b=new.draw(real)
     if real:assert a==b,('pixels',backend,t,cls,mode,n);images.append(hashlib.sha256(a).hexdigest())
     if n in [1,50,750,1500]:assert old.state()==new.state(),('state',n)
     assert not bad,('write outside backup',bad[:3])
     assert n<2200
    assert old.state()==new.state(),('restore',backend,t,cls,mode)
    assert new.u.mem_read(new.active,1)==b'\0'
    # Repeat entry and explicit skip at different points, using already-used state.
    for skip in [0,1,37]:
     for g in [old,new]:
      g.call(g.begin)
      for _ in range(skip):g.call(g.tick)
      g.draw(False);g.call(g.finish)
     assert old.state()==new.state(),('skip restore',skip)
     assert old.draw(True)==new.draw(True),('post skip image',skip)
    assert not bad
    reports.append({'backend':backend,'track':t,'class':cls,'mode':mode,'sampling':cls+1,'full_script_ticks':n,'original_submission_each_tick':True,'excluded_ranges_unwritten':True,'restored_state_identical':True,'skip_ticks':[0,1,37],'frame_hashes':images})
    (R/'analysis/flyover-small-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
    print('PASS',backend,t,cls,mode,n,flush=True)
