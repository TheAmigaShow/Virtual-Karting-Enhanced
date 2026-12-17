"""Exercise the compiled live frame dispatcher in its full-width flyover mode."""
import struct,json
from pathlib import Path
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_INVALID
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
def signed(x):return (x+0x80000000)%0x100000000-0x80000000
reports=[]
for mode in ['AGA','RTG']:
 u,b=load_hunks(R/('build/VK-Live-'+mode));code=bytes(u.mem_read(b[0],0x10000))
 setup,render,keys,dst,frame,trace,due=struct.unpack_from('>7I',code,code.index(b'VKAP')+4)
 flag,cfg,main,affine=struct.unpack_from('>4I',code,code.index(b'VKAF')+4)
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3f0000);put(0x3f0000,0x3f1000)
  u.emu_start(pc,0x3f1000,count=4000000);assert u.reg_read(UC_M68K_REG_PC)==0x3f1000
  assert u.reg_read(UC_M68K_REG_A7)==0x3f0004
 call(setup);put(due,0);u.mem_write(main+0xc7dc,b'\0');u.mem_write(main+0xc7de,b'\0');u.mem_write(main+0xe0e,b'\xff');put(main+0x9b50,0)
 captured=[];hooks=[]
 def returned(uc,pc,size,data):captured.append(bytes(u.mem_read(dst,64000)))
 def entered(uc,pc,size,data):
  if not hooks:
   ret=struct.unpack('>I',u.mem_read(u.reg_read(UC_M68K_REG_A7),4))[0]
   hooks.append(u.hook_add(UC_HOOK_CODE,returned,begin=ret,end=ret))
 u.hook_add(UC_HOOK_CODE,entered,begin=affine,end=affine)
 def invalid(uc,kind,address,size,value,data):
  print('UNMAPPED',mode,hex(address),hex(u.reg_read(UC_M68K_REG_PC)-main),flush=True)
  return False
 u.hook_add(UC_HOOK_MEM_INVALID,invalid)
 cases=0
 for cropped,narrow,angle,zoom in [(c,n,a,z) for c in [0,1] for n in [0,1] for a,z in [(0,4200),(127,10000),(255,8000),(512,18000),(1023,4000)]]:
  u.mem_write(main+0xc7de,bytes([narrow]));u.mem_write(main+0xe0e,bytes([0 if cropped else 255]))
  put(main+0x84a4,angle);put(main+0xc7d4,zoom);call(render)
  assert u.mem_read(flag,1)==b'\x01' and len(captured)==cases+1
  x,y,dx,dy,rx,ry,texture,dest,lut,left,top,width,height=struct.unpack('>13I',u.mem_read(cfg,52))
  tex=bytes(u.mem_read(texture,0x80000));pal=bytes(u.mem_read(lut,256));expected=bytearray([pal[0]])*64000
  for row in range(height*2):
   xx=signed(x+(row//2)*rx+(signed(rx)>>1 if row&1 else 0))>>16
   yy=signed(y+(row//2)*ry+(signed(ry)>>1 if row&1 else 0))&0x7fe00
   for col in range(width*2):
    cx=signed((col//2+1)*dx+(signed(dx)>>1 if col&1 else 0))>>16
    cy=signed((col//2+1)*dy+(signed(dy)>>1 if col&1 else 0))&0xfffffe00
    expected[(top*2+row)*320+left*2+col]=pal[tex[(xx+yy+cx+cy)&0x7ffff]]
  assert captured[-1]==expected
  cases+=1
 reports.append(dict(mode=mode,cases=cases,dispatch='original affine setup to new 1x1 renderer',ground='exact independent oracle before objects/HUD',frame_return='normal stack intact',custom_hardware='unmapped'))
(R/'analysis/live-affine-verification.json').write_text(json.dumps(reports,indent=2)+'\n');print(json.dumps(reports))
