"""Check menus, six resource combinations, flyover skip, countdown and restart."""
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
 active,tick,*_=struct.unpack_from('>7I',code,code.index(b'VKFO')+4)
 menu_api=struct.unpack_from('>6I',code,code.index(b'VKMN')+4) if b'VKMN' in code else None
 def read(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def bad(uc,kind,addr,size,value,data):print('INVALID',hex(addr),'pc',hex(u.reg_read(UC_M68K_REG_PC)-main),flush=True);return False
 u.hook_add(UC_HOOK_MEM_INVALID,bad)
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
  u.emu_start(pc,0xef1000,count=10000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000,hex(u.reg_read(UC_M68K_REG_PC)-main)
 def key(k):u.mem_write(event,bytes([k]));call(render)
 call(setup);call(render)
 if menu_api:
  assert read(phase)==0
  put(menu_api[0],2);key(0x44)
 assert read(phase)==1
 expected=bytearray((R/'build/menu-1.chunky').read_bytes());actual=bytes(u.mem_read(dst,64000))
 assert actual[:190*320]==expected[:190*320] and actual[191*320:]==expected[191*320:]
 key(0x44)
 if menu_api:
  assert read(phase)==0
  put(menu_api[0],4);key(0x44)
 assert read(phase)==2
 for t in range(3):
  for c in range(2):
   put(phase,2);put(track,t);put(cls,c);put(due,0);key(0x44)
   if menu_api:
    assert read(phase)==0
    put(menu_api[0],1);key(0x44)
   assert read(phase)==3 and u.mem_read(active,1)==b'\xff'
   assert read(main+0x7618)==t and bool(u.mem_read(main+0x762a,1)[0])==bool(c)
   flyover_ticks=0
   if c:
    while u.mem_read(active,1)!=b'\0':
     call(tick);flyover_ticks+=1
     assert flyover_ticks<2100
   else:
    for i in range(30):call(tick)
    key(0x44)
   assert u.mem_read(active,1)==b'\0' 
   assert read(main+0x9460)==150
   put(due,1);u.mem_write(keys,b'\xff\0\0\0')
   hashes=[]
   for i in range(180):
    call(render)
    if i in [0,49,99,179]:hashes.append(hashlib.sha256(u.mem_read(dst,64000)).hexdigest())
   assert read(main+0x9460)==0
   pixels=bytes(u.mem_read(dst,64000));pal=(R/'build/integration-palette.rgb').read_bytes()
   if mode=='AGA':(R/f'analysis/session-track-{t}-class-{c}.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(pal[x*3:x*3+3] for x in pixels))
   key(0x13);assert read(main+0x9460)==150 and read(main+0x7608)==0
   put(due,1);call(render);assert hashlib.sha256(u.mem_read(dst,64000)).hexdigest()==hashes[0],(t,c,'restart')
   # Exercise the existing original timeout-to-finished flag rather than force a UI phase.
   put(main+0x57e4,-180);put(due,1);call(render);assert read(phase)==4
   before=bytes(u.mem_read(dst,64000));timer=read(main+0x7608);call(render)
   assert bytes(u.mem_read(dst,64000))==before and read(main+0x7608)==timer
   key(0x37);assert read(phase)==(0 if menu_api else 1)
   reports.append(dict(mode=mode,track=t,cc=125 if c else 100,flyover_ticks=flyover_ticks,frames=hashes,menus=True,restart=True,timeout=True))
   print(mode,t,c,'PASS',flush=True)
assert [r['frames'] for r in reports[:6]]==[r['frames'] for r in reports[6:]]
(R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','native-session')}-verification.json").write_text(json.dumps(reports,indent=2)+'\n')
