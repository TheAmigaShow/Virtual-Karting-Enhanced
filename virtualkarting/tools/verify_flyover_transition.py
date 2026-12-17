"""Check original flyover script progression and exact restoration at handoff."""
import struct,json,hashlib
from pathlib import Path
from unicorn import UC_HOOK_MEM_INVALID
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for mode in ['AGA','RTG']:
 u,b=load_hunks(R/f'build/VK-Flyover-{mode}',memory_size=0x1000000)
 u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
 code=bytes(u.mem_read(b[0],0x10000));api=struct.unpack_from('>7I',code,code.index(b'VKAP')+4)
 setup,render,keys,dst,frame,trace,due=api
 active,tick,main,begin,chip,chipend,fastend=struct.unpack_from('>7I',code,code.index(b'VKFO')+4)
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
  u.emu_start(pc,0xef1000,count=5000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
 def bad(uc,kind,addr,size,value,data):print('unmapped',hex(addr),hex(u.reg_read(UC_M68K_REG_PC)-main),flush=True);return False
 u.hook_add(UC_HOOK_MEM_INVALID,bad)
 # Call setup once, which backs up the relocated race state and initializes flyover.
 call(setup);assert u.mem_read(active,1)==b'\xff'
 # Backup buffers follow the 1036-byte flyover state and stack.
 backup=active+1036
 expected_chip=bytes(u.mem_read(backup,chipend-chip))
 expected_fast=bytes(u.mem_read(backup+chipend-chip,fastend-main))
 changes=set();images=[];ticks=0
 while u.mem_read(active,1)!=b'\0':
  call(tick);ticks+=1
  changes.add(bytes(u.mem_read(main+0x8494,20)))
  if ticks in [1,50,250,750,1500]:
   put(due,0);call(render);images.append(hashlib.sha256(u.mem_read(dst,64000)).hexdigest())
  assert ticks<2100
 assert bytes(u.mem_read(chip,chipend-chip))==expected_chip
 assert bytes(u.mem_read(main,fastend-main))==expected_fast
 put(due,1);u.mem_write(keys,b'\xff\0\0\0');call(render)
 reports.append(dict(mode=mode,flyover_ticks=ticks,camera_states=len(changes),sampled_frames=len(set(images)),handoff='all backed-up state bytes restored exactly',race_after_handoff='render and acceleration tick returned',limitations='original camera script over saved-state assets; not normal race startup'))
 print(reports[-1],flush=True)
(R/'analysis/flyover-transition-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
