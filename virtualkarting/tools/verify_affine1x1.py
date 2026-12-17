"""Compare 1x1 flyover sampling with the original affine renderer and an oracle."""
from pathlib import Path
import json,struct,hashlib
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
u,b=load_hunks(R/'build/affine1x1.hunk',start=0xb00000,memory_size=0x1000000)
full_entry,clip_entry=struct.unpack('>2I',u.mem_read(b[0],8))
mem=(R/'emulation/runtime/race-memory.bin').read_bytes();u.mem_write(0,mem)
base=json.loads((R/'analysis/runtime-main-base.json').read_text())['main_base']
def read(a):return struct.unpack('>I',u.mem_read(a,4))[0]
def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
def signed(v):return (v+0x80000000)%0x100000000-0x80000000
buf=read(base+0x7146);texture=read(base+0xcab8)
lut=(R/'build/race-track-lut.bin').read_bytes();u.mem_write(0xc00000,lut)
results=[]
views=[(0xc996,0xcaa0,0xcb30,0,0,160,100),(0xcb8c,0xcca2,0xcd3a,32,0,96,100),(0xe562,0xe678,0xe710,2,1,156,96),(0xe828,0xe94e,0xe9ca,47,1,66,96)]
angles=[(read(base+0x84a4),read(base+0xc7d4)),(0,4200),(1,6000),(127,10000),(255,8000),(512,18000),(767,12000),(1023,4000)]
for view in views:
 for angle,zoom in angles:
  begin,ready,done,left,top,width,height=view
  u.mem_write(buf,bytes(25600))
  put(base+0x84a4,angle);put(base+0xc7d4,zoom);u.mem_write(base+0xc7de,b'\0')
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000)
  u.emu_start(base+begin,base+ready,count=10000)
  assert u.reg_read(UC_M68K_REG_PC)==base+ready
  x,y,dx,dy=[u.reg_read(r) for r in [UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D7,UC_M68K_REG_D6]]
  rx=-signed(read(base+0xc7cc));ry=signed(read(base+0xc7d0))
  u.emu_start(base+ready,base+done,count=1000000)
  assert u.reg_read(UC_M68K_REG_PC)==base+done
  legacy=bytes(u.mem_read(buf,25600));tex=bytes(u.mem_read(texture,0x80000))
  cfg=[x,y,dx,dy,rx,ry,texture,0xc10010,0xc00000,left,top,width,height]
  u.mem_write(0xc01000,struct.pack('>13I',*(v&0xffffffff for v in cfg)))
  u.mem_write(0xc10000,b'G'*64032)
  u.reg_write(UC_M68K_REG_A0,0xc01000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
  u.emu_start(clip_entry,0xef1000,count=3000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
  actual=bytes(u.mem_read(0xc10010,64000));expected=bytearray([lut[0]])*64000
  for row in range(height*2):
   xx=signed(x+(row//2)*rx+(signed(rx)>>1 if row&1 else 0))>>16
   yy=signed(y+(row//2)*ry+(signed(ry)>>1 if row&1 else 0))&0x7fe00
   for col in range(width*2):
    cx=signed((col//2+1)*dx+(signed(dx)>>1 if col&1 else 0))>>16
    cy=signed((col//2+1)*dy+(signed(dy)>>1 if col&1 else 0))&0xfffffe00
    expected[(row+top*2)*320+left*2+col]=lut[tex[(xx+yy+cx+cy)&0x7ffff]]
  assert actual==expected
  legacy_pixels=bytes(lut[legacy[(99-row)*256+48+col]] for row in range(100) for col in range(160))
  even=bytes(actual[row*640+col*2] for row in range(100) for col in range(160))
  assert even==legacy_pixels,(angle,zoom,sum(a!=b for a,b in zip(even,legacy_pixels)))
  assert bytes(u.mem_read(0xc10000,16))==b'G'*16 and bytes(u.mem_read(0xc1fa10,16))==b'G'*16
  results.append(dict(view=[left,top,width,height],angle=angle,zoom=zoom,sha256=hashlib.sha256(actual).hexdigest()))

report=dict(cases=results,original_sample_pixels='all 512000 exact',full_resolution_pixels='all 2048000 match independent oracle',guards='intact',scope='all four original affine variants; renderer only')
(R/'analysis/affine1x1-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
