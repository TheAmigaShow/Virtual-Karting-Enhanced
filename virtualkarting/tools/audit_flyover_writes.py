"""Observe original-state writes across all track scripts, including renderer writes."""
from pathlib import Path
import struct,json
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];report=[]
for t in range(3):
 u,b=load_hunks(R/'build/VK-Filter-AGA',memory_size=0x4000000);code=bytes(u.mem_read(b[0],80000))
 def tag(s,n):return struct.unpack_from('>'+str(n)+'I',code,code.index(s)+4)
 setup,render,keys,dst,frame,trace,due=tag(b'VKAP',7)
 active,tick,main,begin,chip,chipend,fastend=tag(b'VKFO',7)
 reset,_,_,_=tag(b'VKFR',4);phase,track,cls,event,load,prepare,palette=tag(b'VKSE',7)
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3f00000);put(0x3f00000,0x3f10000)
  u.emu_start(pc,0x3f10000,count=15000000);assert u.reg_read(UC_M68K_REG_PC)==0x3f10000,hex(u.reg_read(UC_M68K_REG_PC))
 put(track,t);put(cls,1);put(phase,3);call(load);call(reset)
 hits=set()
 copy_pc=b[0]+code.index(bytes.fromhex("22d85380"))
 def write(uc,kind,a,size,value,data):
  if u.reg_read(UC_M68K_REG_PC)==copy_pc:return
  if chip<=a<fastend:
   for x in range(a,a+size):hits.add(x-chip)
 h=u.hook_add(UC_HOOK_MEM_WRITE,write,begin=chip,end=fastend-1)
 call(begin);n=0
 while u.mem_read(active,1)!=b'\0':
  call(tick);n+=1
  if n in [1,50,250,750,1500]:put(due,0);call(render)
  assert n<2200
 u.hook_del(h)
 # Restore copies themselves write everything: only capture while active, fixed below.
 report.append({'track':t,'ticks':n,'write_bytes':len(hits),'offsets':sorted(hits)})
 print(t,n,len(hits),flush=True)
(R/'analysis/flyover-write-audit.json').write_text(json.dumps(report)+'\n')
