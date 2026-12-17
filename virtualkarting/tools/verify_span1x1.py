"""Differentially test 1x1 span against the original code on all three tracks."""
from pathlib import Path
import struct,random
from unicorn import *
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];rng=random.Random(1059)
u,bases=load_hunks(R/'build/span1x1.hunk');entry=struct.unpack('>I',u.mem_read(bases[0],4))[0]
BASE=0x50000;STOP=0x80000;STACK=0x90000;TEX=0x100000;DST=0x200000
u.mem_write(BASE,(R/'analysis/unpacked.hunk00.bin').read_bytes())
def run(pc,end,x,y,dx,dy):
 for r,v in [(UC_M68K_REG_SR,0x2000),(UC_M68K_REG_A0,DST),(UC_M68K_REG_A1,TEX),(UC_M68K_REG_D0,x),(UC_M68K_REG_D1,y),(UC_M68K_REG_D4,0x7fe00),(UC_M68K_REG_D6,dy),(UC_M68K_REG_D7,dx),(UC_M68K_REG_A7,STACK)]:u.reg_write(r,v&0xffffffff)
 u.mem_write(STACK,struct.pack('>I',STOP));u.mem_write(DST-16,b'\xa5'*352)
 u.emu_start(pc,end,count=30000);assert u.reg_read(UC_M68K_REG_PC)==end

def address(x,y):
 t=y&0x7fe00
 return (t&0xffff0000)|((t+(x>>16))&0xffff)
changed=0
for track in range(3):
 texture=(R/f'analysis/track{track}.decoded.bin').read_bytes()[:0x80000]
 # Original loader supplies wrap/guard space following the 512x1024 map.
 u.mem_write(TEX,texture+texture[:0x10000])
 for case in range(30):
  x=rng.randrange(200,800)<<16;y=rng.randrange(1024)<<9
  dx=rng.randrange(-0x20001,0x20002);dy=rng.randrange(-511,512)
  run(BASE+0xc8d4,BASE+0xc934,x,y,dx,dy);original=bytes(u.mem_read(DST,160))
  run(entry,STOP,x,y,dx,dy);actual=bytes(u.mem_read(DST,320))
  assert actual[::2]==original,(track,case)
  expected=[]
  for i in range(160):
   sx=(x-(i+1)*dx)&0xffffffff;sy=(y-(i+1)*dy)&0xffffffff
   expected.extend([texture[address(sx,sy)%0x80000],texture[address((sx-(dx//2))&0xffffffff,(sy-(dy//2))&0xffffffff)%0x80000]])
  assert actual==bytes(expected),(track,case,'reference')
  assert bytes(u.mem_read(DST-16,16))==b'\xa5'*16 and bytes(u.mem_read(DST+320,16))==b'\xa5'*16
  changed+=sum(a!=b for a,b in zip(actual[::2],actual[1::2]))
 print(f'PASS: track {track}, 30 signed-step spans; original even samples, new midpoints, and guards verified.')
assert changed>0
print(f'PASS: {changed} midpoint samples differ from the adjacent original sample; this is resampling, not duplication.')

# The corrected entry must sign-extend X and carry across texture row blocks.
wrapped=struct.unpack('>I',u.mem_read(bases[0]+4,4))[0]
texture=(R/'analysis/track0.decoded.bin').read_bytes()[:0x80000]
u.mem_write(TEX,texture)
for xinteger in [-513,-223,-1,0,511,513]:
 for texrow in [0,128,256,1023]:
  x=xinteger<<16;y=texrow<<9;dx=-238074;dy=0
  run(wrapped,STOP,x,y,dx,dy)
  expected=[]
  for i in range(160):
   sx=(x-(i+1)*dx)&0xffffffff;sy=(y-(i+1)*dy)&0xffffffff
   for xx,yy in [(sx,sy),((sx-(dx//2))&0xffffffff,sy)]:
    xi=xx>>16;xi=xi-65536 if xi>=32768 else xi
    expected.append(texture[((yy&0x7fe00)+xi)&0x7ffff])
  assert bytes(u.mem_read(DST,320))==bytes(expected)
  assert bytes(u.mem_read(DST-16,16))==b'\xa5'*16 and bytes(u.mem_read(DST+320,16))==b'\xa5'*16
print('PASS: corrected signed X and full-texture wrap at row-block and texture boundaries, with output guards.')
