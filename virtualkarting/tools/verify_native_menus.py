"""Main/options/qualifying paths through assembled code with hardware unmapped."""
import hashlib,json,struct,os
from pathlib import Path
from unicorn import UC_HOOK_MEM_INVALID
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]; reports=[]
for backend in ['AGA','RTG']:
 u,b=load_hunks(R/f"build/{os.environ.get('VK_BUILD_PREFIX','VK-Menus')}-{backend}",memory_size=0x1000000)
 u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
 code=bytes(u.mem_read(b[0],65536))
 def api(tag,n):return struct.unpack_from(f'>{n}I',code,code.index(tag)+4)
 setup,render,keys,dst,frame,trace,due=api(b'VKAP',7)
 reset,main,h16,heads=api(b'VKFR',4)
 phase,track,cls,event,load,prepare,palette=api(b'VKSE',7)
 choice,mode,view,manual,option,seed=api(b'VKMN',6)
 active,tick,*_=api(b'VKFO',7)
 _,_,_,_,hardware,*_=api(b'VKAU',8)
 init,collect,*_=api(b'VKRC',8)
 def read(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
  u.emu_start(pc,0xef1000,count=10000000)
  assert u.reg_read(UC_M68K_REG_PC)==0xef1000,hex(u.reg_read(UC_M68K_REG_PC)-main)
 def bad(uc,kind,addr,size,value,data):
  print('INVALID',backend,hex(addr),'pc',hex(u.reg_read(UC_M68K_REG_PC)-main),flush=True);return False
 u.hook_add(UC_HOOK_MEM_INVALID,bad)
 def key(k):u.mem_write(event,bytes([k]));call(render)
 def photo(name):
  p=read(palette)
  pal=(R/(f'build/menu-{p}.rgb' if p<4 else 'build/integration-palette.rgb')).read_bytes()
  pixels=bytes(u.mem_read(dst,64000))
  if backend=='AGA':(R/f'analysis/menus-{name}.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(pal[x*3:x*3+3] for x in pixels))
  return hashlib.sha256(pixels).hexdigest()
 call(setup);call(render);assert read(phase)==0 and read(choice)==1
 main_hash=photo('main')
 before=bytes(u.mem_read(dst,64000));call(render);assert bytes(u.mem_read(dst,64000))==before
 # Kart and track changes return to main, not directly into gameplay.
 key(0x4e);key(0x44);assert read(phase)==1
 key(0x4f);key(0x44);assert read(phase)==0 and read(cls)==0
 key(0x4e);key(0x4e);key(0x44);assert read(phase)==2
 key(0x4e);key(0x44);assert read(phase)==0 and read(track)==2
 # Original view and gearbox flags, explicit defaults and return action.
 key(0x4f);key(0x44);assert read(phase)==5 and read(palette)==3
 key(0x4e);key(0x4d);key(0x4e);assert read(view)==1 and read(manual)==1
 options_hash=photo('options')
 options_body_hash=hashlib.sha256(bytes(u.mem_read(dst,187*320))).hexdigest()
 assert any(u.mem_read(dst+86*320+16,150)),'options help must be visible'
 key(0x13);assert read(view)==read(manual)==0
 key(0x4d);key(0x44);assert read(phase)==0
 # Independent original qualifying-record comparison oracle for all six slots.
 original_table=bytes(u.mem_read(main+0x3668,72))
 for t in range(3):
  for c in range(2):
   put(track,t);put(cls,c);put(mode,0);put(phase,3)
   put(main+0x7618,t);u.mem_write(main+0x762a,bytes([255*c]))
   put(main+0x7604,1200)
   u.mem_write(main+0x3668,original_table)
   u.emu_start(main+0x5266,main+0x537c,count=10000)
   assert u.reg_read(UC_M68K_REG_PC)==main+0x537c
   expected=bytes(u.mem_read(main+0x3668,72))
   u.mem_write(main+0x3668,original_table);call(collect)
   assert bytes(u.mem_read(main+0x3668,72))==expected
 # Fresh, unqualified baseline before the rendering matrix.
 call(init)
 hashes=[];race2d=[]
 for t in range(3):
  for c in range(2):
   for v in range(2):
    put(phase,0);put(choice,0);put(track,t);put(cls,c);put(view,v);put(manual,1);put(due,0)
    u.mem_write(hardware+0xb8,b'\0\x20')
    key(0x44);assert read(phase)==3 and read(mode)==0
    key(0x44);assert u.mem_read(active,1)==b'\0'
    assert u.mem_read(main+0x7627,1)==b'\xff' and u.mem_read(main+0x57e8,1)==b'\0'
    assert bool(u.mem_read(main+0xc7dc,1)[0])==(not bool(v))
    assert u.mem_read(main+0x7624,1)==b'\0'
    assert read(main+0x5254)==6
    assert u.mem_read(hardware+0xb8,2)==b'\0\0','stale opponent sound in qualifying'
    put(due,1);u.mem_write(keys,b'\xff\0\0\0')
    for _ in range(160):call(render)
    assert read(main+0x9460)==0 and read(phase)==3
    # A negative race allowance cannot end qualifying.
    put(main+0x57e4,-1000);call(render);assert read(phase)==3
    put(due,0);put(main+0x9408,2)
    key(0x32);assert read(main+0x9408)==3
    key(0x31);assert read(main+0x9408)==2
    call(render);hashes.append(photo(f'qualify-{t}-{c}-{v}'))
    key(0x44);assert read(phase)==4 and read(main+0x761c)==3
    photo('qualify-results')
    key(0x13);assert read(phase)==3 and read(main+0x9460)==150
    key(0x37);assert read(phase)==0
    if v:
     put(choice,1);key(0x44);key(0x44)
     assert read(mode)==1 and u.mem_read(main+0x7627,1)==b'\0'
     put(due,1)
     for _ in range(160):call(render)
     race2d.append(photo(f'race2d-{t}-{c}'))
     key(0x37);put(due,0)
    print(backend,'qualifying',t,c,v,'PASS',flush=True)
 # Saved qualifying best must feed the original grid/difficulty next launch.
 for t in range(3):
  for c in range(2):
   put(track,t);put(cls,c);call(load)
   put(main+0x3668+(2*t+c)*4,100)
   call(reset);assert read(main+0x5254)==1,(t,c)
 reports.append(dict(backend=backend,binary_sha256=hashlib.sha256((R/f"build/{os.environ.get('VK_BUILD_PREFIX','VK-Menus')}-{backend}").read_bytes()).hexdigest(),
  main_sha256=main_hash,options_sha256=options_hash,options_body_sha256=options_body_hash,qualifying_frames=hashes,race2d_frames=race2d,
  qualifying_cases=12,qualifying_original_record_cases=6,grid_from_saved_records=True,
  manual_gears=True,static_menu_stable=True,hardware='unmapped'))
assert reports[0]['qualifying_frames']==reports[1]['qualifying_frames']
assert reports[0]['race2d_frames']==reports[1]['race2d_frames']
assert reports[0]['main_sha256']==reports[1]['main_sha256']
if os.environ.get('VK_BUILD_PREFIX')=='VK-Intro':
 # AGA alone advertises TAB PAL/NTSC in rows 187..194.
 assert reports[0]['options_body_sha256']==reports[1]['options_body_sha256']
 assert reports[0]['options_sha256']!=reports[1]['options_sha256']
else:
 assert reports[0]['options_sha256']==reports[1]['options_sha256']
(R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','menus')}-qualifying-verification.json").write_text(json.dumps(reports,indent=2)+'\n')
