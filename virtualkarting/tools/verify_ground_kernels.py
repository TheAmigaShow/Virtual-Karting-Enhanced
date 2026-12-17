"""Exact low-row/span checks against previous code and independent wrapping."""
from pathlib import Path
import struct,random,subprocess,json
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
s="""        section code,code
        dc.l vk_row1x1,vk_row_low,vk_span_low
        include 'row1x1.s'
        include 'span_low.s'
"""
(R/'work/ground-kernels.s').write_text(s)
subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-kick1hunks','-Iprototype','-o','build/ground-kernels','work/ground-kernels.s'],cwd=R,check=True)
u,b=load_hunks(R/'build/ground-kernels');full,low,span=struct.unpack('>3I',u.mem_read(b[0],12))
CAM,TABLE,TEX,DST,STACK,STOP=0x50000,0x60000,0x100000,0x200000,0x300000,0x310000
u.mem_write(TABLE,(R/'analysis/unpacked.hunk15.bin').read_bytes()[:0x4000])
rng=random.Random(1059)
def call(pc,regs):
 u.reg_write(UC_M68K_REG_SR,0x2000)
 for reg,v in regs.items():u.reg_write(reg,v&0xffffffff)
 u.reg_write(UC_M68K_REG_A7,STACK);u.mem_write(STACK,struct.pack('>I',STOP))
 u.emu_start(pc,STOP,count=10000);assert u.reg_read(UC_M68K_REG_PC)==STOP
 return tuple(u.reg_read(r) for r in [UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D6,UC_M68K_REG_D7])
rows=0
for i in range(1000):
 h=rng.randrange(-100,100);n=rng.choice([-2147483647,2147483647,-1500000000,1500000000,0,rng.randrange(-2**31,2**31)])
 cam=[h,rng.randrange(-2**31,2**31),rng.randrange(-2**31,2**31),n,rng.randrange(1024)]
 u.mem_write(CAM,struct.pack('>5I',*[v&0xffffffff for v in cam]))
 for row in [h,h-1,h+1,rng.randrange(-100,100)]:
  regs={UC_M68K_REG_D0:row*2,UC_M68K_REG_A0:CAM,UC_M68K_REG_A1:TABLE}
  assert call(full,regs)==call(low,regs),(cam,row)
  rows+=1
lut=(R/'build/race-track-lut.bin').read_bytes();spans=0
for track in range(3):
 texture=(R/f'analysis/track{track}.decoded.bin').read_bytes()[:0x80000]
 mapped=bytes(lut[p] for p in texture);u.mem_write(TEX,mapped)
 for i in range(200):
  x,y,dx,dy=[rng.randrange(2**32) for _ in range(4)]
  if i<24:x=([-513,-223,-1,0,511,513][i%6]<<16)&0xffffffff;y=[0,128,256,1023][i//6]<<9
  u.mem_write(DST-16,b'\xa5'*192)
  regs={UC_M68K_REG_D0:x,UC_M68K_REG_D1:y,UC_M68K_REG_D6:dy,UC_M68K_REG_D7:dx,UC_M68K_REG_A0:DST,UC_M68K_REG_A1:TEX}
  actual=call(span,regs);expected=[]
  for p in range(160):
   x=(x-dx)&0xffffffff;y=(y-dy)&0xffffffff;xi=x>>16;xi=xi-65536 if xi>=32768 else xi
   expected.append(lut[texture[((y&0x7fe00)+xi)&0x7ffff]])
  assert bytes(u.mem_read(DST,160))==bytes(expected),(track,i)
  assert bytes(u.mem_read(DST-16,16))==b'\xa5'*16 and bytes(u.mem_read(DST+160,16))==b'\xa5'*16
  assert actual==(x,y,dy,dx)
  spans+=1
report=dict(rows=rows,spans=spans,pixels_exact=True,signed_wrap_and_guards=True)
(R/'analysis/ground-kernels-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
