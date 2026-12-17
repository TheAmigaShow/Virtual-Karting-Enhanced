"""Compare executed 68030 instructions, not cycle-accurate FPS measurements."""
from pathlib import Path
import struct,json,hashlib
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
results=[];frames=[]
for name in ['VK-Live-AGA-before-optimisation','VK-Live-AGA']:
 u,b=load_hunks(R/'build'/name);code=bytes(u.mem_read(b[0],0x10000));p=code.index(b'VKAP')
 setup,render,keys,dst,frame,_=struct.unpack_from('>6I',code,p+4)
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3f0000);u.mem_write(0x3f0000,struct.pack('>I',0x3f1000))
  u.emu_start(pc,0x3f1000,count=4000000);assert u.reg_read(UC_M68K_REG_PC)==0x3f1000
 call(setup)
 u.mem_write(keys,bytes([255,0,0,0]))
 for _ in range(12):call(render)
 instructions=[0]
 def count(uc,pc,size,data):instructions[0]+=1
 hook=u.hook_add(UC_HOOK_CODE,count)
 u.ctl_remove_cache(0,0x400000)
 call(render);u.hook_del(hook)
 raw=bytes(u.mem_read(dst,64000));frames.append(raw)
 results.append(dict(executable=name,render_instructions=instructions[0],frame_sha256=hashlib.sha256(raw).hexdigest()))
assert frames[0]==frames[1]
u,b=load_hunks(R/'build/c2p_harness.hunk');init,c2p=struct.unpack('>2I',u.mem_read(b[0],8))
u.mem_write(0x180000,frames[1])
for reg,v in [(UC_M68K_REG_D0,320),(UC_M68K_REG_D1,200),(UC_M68K_REG_D3,0)]:u.reg_write(reg,v)
call(init)
u.reg_write(UC_M68K_REG_A0,0x180000);u.reg_write(UC_M68K_REG_A1,0x200000)
instructions=[0];u.hook_add(UC_HOOK_CODE,count);call(c2p)
old,new=[r['render_instructions'] for r in results]
report=dict(scope=__doc__,renderers=results,c2p_instructions=instructions[0],renderer_instruction_reduction_percent=round((old-new)*100/old,2),combined_render_c2p_reduction_percent=round((old-new)*100/(old+instructions[0]),2),pixels='exact',aga_vblank_waits_per_frame_before=2,aga_vblank_waits_per_frame_after=1,rtg_vblank_waits_per_frame=1)
(R/'analysis/aga-performance-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
