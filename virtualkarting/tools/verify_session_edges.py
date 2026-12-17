"""Exercise stopped/paused/off-track/best-lap/finish paths without mapped hardware."""
import struct,json,hashlib,os
from pathlib import Path
from unicorn import UC_HOOK_MEM_INVALID
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for mode in ['AGA','RTG']:
 u,b=load_hunks(R/f"build/{os.environ.get('VK_BUILD_PREFIX','VK-Session')}-{mode}",memory_size=0x1000000)
 u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
 code=bytes(u.mem_read(b[0],65536))
 setup,render,keys,dst,frame,trace,due=struct.unpack_from('>7I',code,code.index(b'VKAP')+4)
 reset,main,h16,heads=struct.unpack_from('>4I',code,code.index(b'VKFR')+4)
 phase,track,cls,event,load,prepare,palette=struct.unpack_from('>7I',code,code.index(b'VKSE')+4)
 status,updates,effects,pending,hw,_,_,_=struct.unpack_from('>8I',code,code.index(b'VKAU')+4)
 def read(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
  u.emu_start(pc,0xef1000,count=10000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000,hex(u.reg_read(UC_M68K_REG_PC)-main)
 def bad(uc,kind,addr,size,value,data):print('INVALID',hex(addr),'pc',hex(u.reg_read(UC_M68K_REG_PC)-main),flush=True);return False
 u.hook_add(UC_HOOK_MEM_INVALID,bad)
 call(setup);put(track,1);put(cls,1);call(load);call(reset);put(phase,3)
 # Pause writes all audio volumes zero; the old saved-state tests missed this branch.
 u.mem_write(main+0x7623,b'\xff');put(due,1);call(render)
 assert u.mem_read(hw+0xa8,2)==b'\0\0';u.mem_write(main+0x7623,b'\0')
 # Stopped kart and stopped engine.
 put(main+0x93f8,0);put(main+0x943c,0);put(main+0x9440,0);call(render)
 # Feed original continuation routines, using the same hardware-proxy A7.
 slot=read(main+0x7b22)
 def original(off):
  old=read(slot);put(slot,0xef8000);put(0xef8000,0xef1000)
  u.reg_write(UC_M68K_REG_A7,hw+0x1c9)
  u.emu_start(main+off,0xef1000,count=1000000)
  assert u.reg_read(UC_M68K_REG_PC)==0xef1000,hex(u.reg_read(UC_M68K_REG_PC)-main)
  put(slot,old)
 # Legitimate lap-counter handler with controlled race state. This is a branch
 # test, not a claim that a simulated driver completed five physical laps.
 put(main+0x75f0,1);put(main+0x75fc,1200);put(main+0x7604,1400);put(main+0x9460,0)
 original(0x8a86);assert read(main+0x75f0)==2 and read(main+0x7604)==1200
 assert u.mem_read(pending,1)==b'\xff','best-lap sound event missing'
 # Fifth lap, six-second finish delay, final results, then restart.
 put(main+0x75f0,4);put(main+0x75fc,1300);put(main+0x7608,6500)
 original(0x8a86);assert read(main+0x75f0)==5
 put(main+0x75fc,300);put(due,1);call(render);assert read(phase)==4 and read(main+0x761c)==2
 assert read(main+0x7608)==6500
 pal=(R/'build/integration-palette.rgb').read_bytes();pixels=bytes(u.mem_read(dst,64000))
 (R/f'analysis/session-results-{mode.lower()}.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(pal[x*3:x*3+3] for x in pixels))
 u.mem_write(event,b'\x13');call(render);assert read(phase)==3 and read(main+0x9460)==150
 reports.append(dict(mode=mode,paused=True,stopped=True,best_lap=True,finish=True,restart=True,hardware='unmapped',scope='controlled original branch tests, not autonomous full-race driving',results_sha256=hashlib.sha256(pixels).hexdigest()))
 print(mode,'PASS',flush=True)
assert reports[0]['results_sha256']==reports[1]['results_sha256']
(R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','session')}-edge-verification.json").write_text(json.dumps(reports,indent=2)+'\n')
