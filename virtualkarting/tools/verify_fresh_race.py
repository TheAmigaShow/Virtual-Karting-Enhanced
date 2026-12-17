"""Exercise original fresh-race stages and dynamic HUD on both native backends."""
import struct,json,hashlib
from pathlib import Path
from unicorn import UC_HOOK_MEM_INVALID
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for mode in ['AGA','RTG']:
 u,b=load_hunks(R/f'build/VK-Fresh-{mode}',memory_size=0x1000000)
 u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
 code=bytes(u.mem_read(b[0],65536))
 setup,render,keys,dst,frame,trace,due=struct.unpack_from('>7I',code,code.index(b'VKAP')+4)
 reset,main,h16,heads=struct.unpack_from('>4I',code,code.index(b'VKFR')+4)
 def read(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def bad(uc,kind,addr,size,value,data):print('INVALID',hex(addr),'pc',hex(u.reg_read(UC_M68K_REG_PC)-main),flush=True);return False
 u.hook_add(UC_HOOK_MEM_INVALID,bad)
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
  u.emu_start(pc,0xef1000,count=6000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000,hex(u.reg_read(UC_M68K_REG_PC)-main)
 fields=[0x75f0,0x7608,0x9460,0x8350,0x8358,0x835c,0x941c,0x943c]
 def state():return [read(main+x) for x in fields]
 call(setup);initial=state();assert initial[:3]==[0xffffffff,0,150],initial
 put(due,1);u.mem_write(keys,b'\xff\0\0\0')
 hud=set();frames=[]
 for i in range(180):
  call(render);hud.add(bytes(u.mem_read(heads,32)))
  if i in [0,49,99,148,149,179]:
   pixels=bytes(u.mem_read(dst,64000));frames.append(hashlib.sha256(pixels).hexdigest())
   palette=(R/'build/integration-palette.rgb').read_bytes()
   (R/f'analysis/fresh-{mode.lower()}-{i:03}.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(palette[x*3:x*3+3] for x in pixels))
   print(mode,i,state(),flush=True)
 assert read(main+0x9460)==0 and read(main+0x7608)==31
 call(reset);assert state()==initial,(initial,state())
 put(due,1);call(render)
 assert hashlib.sha256(u.mem_read(dst,64000)).hexdigest()==frames[0],'restart frame diverged'
 reports.append(dict(mode=mode,countdown_ticks=150,race_timer_after_180_ticks=31,hud_pointer_states=len(hud),restart='initial fields and first frame match',hardware='CIA and custom registers unmapped',frames=frames))
 print(reports[-1],flush=True)
assert reports[0]['frames']==reports[1]['frames'],'AGA/RTG renderer divergence'
(R/'analysis/fresh-race-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
