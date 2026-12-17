"""Differential grouped compositor validation, including arbitrary-LUT fallback."""
from pathlib import Path
import struct,random,subprocess,json
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
s='''        section code,code
        dc.l hud_sprite2,cockpit_composite,reference_sprite2,reference_cockpit,hud_lut,cockpit_lut
        include 'hud_composite.s'
hud_lut: incbin 'build/integration-hud-lut.bin'
cockpit_lut: incbin 'build/integration-cockpit-lut.bin'
'''
for f in ['hud_sprite2.s','cockpit_composite.s']:
 s+=(R/'work/composite-baseline'/f).read_text().replace('hud_sprite2','reference_sprite2').replace('cockpit_composite','reference_cockpit').replace('cockpit_remap','reference_remap')
(R/'work/chunky-groups-test.s').write_text(s)
subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-kick1hunks','-Iprototype','-o','build/chunky-groups-test','work/chunky-groups-test.s'],cwd=R,check=True)
u,b=load_hunks(R/'build/chunky-groups-test',memory_size=0x1000000)
h,k,rh,rk,hl,kl=struct.unpack('>6I',u.mem_read(b[0],24));rng=random.Random(567)
src1,src2,desc,dst,lutx=0x100000,0x110000,0x120000,0x200000,0x130000
one=rng.randbytes(512*16);two=rng.randbytes(512*16)
u.mem_write(src1,one);u.mem_write(src2,two);u.mem_write(lutx,bytes([7,0,255,23,0,8,0,0,15,0,199,0,0,0,0,0]))
blank=rng.randbytes(64000)
regs=[UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
def run(fn,lut):
 u.mem_write(dst-16,b'Z'*16+blank+b'Z'*16)
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);u.mem_write(0xef0000,struct.pack('>I',0xef1000))
 u.reg_write(UC_M68K_REG_A0,desc);u.reg_write(UC_M68K_REG_A1,dst);u.reg_write(UC_M68K_REG_A2,lut)
 before=[u.reg_read(r) for r in regs];u.emu_start(fn,0xef1000,count=3000000)
 assert u.reg_read(UC_M68K_REG_PC)==0xef1000
 assert [u.reg_read(r) for r in regs]==before
 assert bytes(u.mem_read(dst-16,16))==b'Z'*16 and bytes(u.mem_read(dst+64000,16))==b'Z'*16
 return bytes(u.mem_read(dst,64000))
cases=[(x,y,height) for x in [-65,-64,-63,-33,-1,0,1,2,7,31,32,255,256,257,288,319,320] for y,height in [(-2,5),(0,1),(195,10),(200,1),(-10,5)]]
cases += [(0,y,height) for y,height in [(0,0),(0,-1),(0,513),(-400,512),(0,200)]]
count=0
for kind in range(11):
 fn,ref,lut=(h,rh,hl+kind*16) if kind<8 else ((k,rk,kl) if kind==8 else ((h,rh,lutx) if kind==9 else (k,rk,lutx)))
 for x,y,height in cases:
  u.mem_write(desc,struct.pack('>IIiii',src1,src2,x,y,height))
  assert run(fn,lut)==run(ref,lut),(kind,x,y,height)
  count+=1
 print(kind,'PASS',flush=True)
assert bytes(u.mem_read(src1,len(one)))==one and bytes(u.mem_read(src2,len(two)))==two
# Fully empty and mixed empty/nonempty 32-pixel blocks exercise the skip path.
for pattern in [bytes(512*16), (bytes(4)+b'\xff'*4)*1024]:
 u.mem_write(src1,pattern);u.mem_write(src2,pattern)
 for fn,ref,lut in [(h,rh,hl),(k,rk,kl)]:
  u.mem_write(desc,struct.pack('>IIiii',src1,src2,1,0,10))
  assert run(fn,lut)==run(ref,lut)
  count+=1
 assert bytes(u.mem_read(src1,len(pattern)))==pattern and bytes(u.mem_read(src2,len(pattern)))==pattern
u.mem_write(src1,one);u.mem_write(src2,two)
report=dict(cases=count,pixels_exact=True,guards=True,register_preservation=True,source_unchanged=True,arbitrary_palette_fallback=True)
(R/'analysis/chunky-groups-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
