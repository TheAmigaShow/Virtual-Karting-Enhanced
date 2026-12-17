"""Full-frame comparison of pre-sky and direct-sky compiled AGA/RTG builds."""
import struct,json
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
class Game:
 def __init__(self,name):
  self.u,b=load_hunks(R/'build'/name);code=bytes(self.u.mem_read(b[0],0x10000));p=code.index(b'VKAP')
  self.setup,self.render,self.keys,self.dst,self.frame,self.trace,self.due=struct.unpack_from('>7I',code,p+4)
  pat=(R/'analysis/unpacked.hunk00.bin').read_bytes()[0xa0:0xb2]
  ram=bytes(self.u.mem_read(0,0x400000));self.main=ram.index(pat)-0xa0
  self.call(self.setup)
 def call(self,pc):
  self.u.reg_write(UC_M68K_REG_SR,0x2000);self.u.reg_write(UC_M68K_REG_A7,0x3f0000);self.u.mem_write(0x3f0000,struct.pack('>I',0x3f1000))
  self.u.emu_start(pc,0x3f1000,count=4000000);assert self.u.reg_read(UC_M68K_REG_PC)==0x3f1000
 def put(self,address,value):self.u.mem_write(address,struct.pack('>I',value&0xffffffff))
 def draw(self,h,heading,texture,profile=False):
  self.put(self.due,0);self.put(self.main+0x8494,h);self.put(self.main+0x84a4,heading);self.put(self.main+0xc408,texture)
  count=[0]
  def hook(u,pc,size,data):count[0]+=1
  if profile:
   handle=self.u.hook_add(UC_HOOK_CODE,hook);self.u.ctl_remove_cache(0,0x400000)
  self.call(self.render)
  if profile:self.u.hook_del(handle)
  return bytes(self.u.mem_read(self.dst,64000)),count[0]
results=[]
for mode in ['AGA','RTG']:
 old=Game('VK-Live-'+mode+'-before-sky');new=Game('VK-Live-'+mode)
 cases=0;perf=[]
 for texture in [0,1]:
  for h in [-20,-1,0,20,48,49,50,51]:
   for heading in [0,1,255,512,1023]:
    a,_=old.draw(h,heading,texture);b,_=new.draw(h,heading,texture)
    assert a==b,(mode,texture,h,heading,next(i for i in range(64000) if a[i]!=b[i]))
    cases+=1
  for h in [-20,0,20,48]:
   a,ac=old.draw(h,255,texture,True);b,bc=new.draw(h,255,texture,True);assert a==b
   perf.append(dict(textured=bool(texture),horizon=h,before_instructions=ac,after_instructions=bc,reduction_percent=round(100*(ac-bc)/ac,2)))
 for h,heading,texture in [(0,1023,1),(49,0,0),(50,0,0),(50,255,1),(49,0,0),(51,0,1),(0,0,0)]:
  a,_=old.draw(h,heading,texture);b,_=new.draw(h,heading,texture);assert a==b,(mode,'transition',h,texture);cases+=1
 results.append(dict(mode=mode,complete_frames=cases,pixels='exact',profiles=perf))
 print(mode,cases,'frames exact',flush=True)
(R/'analysis/live-sky-verification.json').write_text(json.dumps(dict(results=results,measurement='executed CPU instructions, not cycle-accurate FPS'),indent=2)+'\n')
