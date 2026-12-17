"""Test planar overlays against existing chunky compositors at clipped boundaries."""
import struct,subprocess,random,json
from pathlib import Path
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
(R/'work/overlay-test.s').write_text('''        section code,code
        dc.l planar_sprite2,planar_cockpit,hud_sprite2,cockpit_composite,hud_lut,cockpit_lut
        include 'hud_composite.s'
        include 'planar_overlay.s'
hud_lut: incbin 'build/integration-hud-lut.bin'
cockpit_lut: incbin 'build/integration-cockpit-lut.bin'
live_heads: dcb.l 8,0
live_pairs: dcb.l 15,0
''')
subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-kick1hunks','-Iprototype','-o','build/overlay-test','work/overlay-test.s'],cwd=R,check=True)
u,b=load_hunks(R/'build/overlay-test',memory_size=0x1000000)
ps,pc,cs,cc,hl,cl=struct.unpack('>6I',u.mem_read(b[0],24))
rng=random.Random(912);src1=0x100000;src2=0x110000;desc=0x120000;chunky=0x200000;planar=0x300000
u.mem_write(src1,rng.randbytes(512*16));u.mem_write(src2,rng.randbytes(512*16))
blank=bytes([37])*64000;base=b''.join(bytes([255 if 37&(1<<bit) else 0])*8000 for bit in range(8))
regs=[UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
def call(fn,dest,lut):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);u.mem_write(0xef0000,struct.pack('>I',0xef1000))
 u.reg_write(UC_M68K_REG_A0,desc);u.reg_write(UC_M68K_REG_A1,dest);u.reg_write(UC_M68K_REG_A2,lut)
 before=[u.reg_read(r) for r in regs]
 u.emu_start(fn,0xef1000,count=1000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
 assert [u.reg_read(r) for r in regs]==before
cases=[(x,y,h) for x in sorted(set([-65,-64,-63,-33,-32,-1,*range(32),*range(287,321)])) for y,h in [(-1,3),(0,1),(195,10),(200,1)]]
for kind in range(9):
 lut=hl+kind*16 if kind<8 else cl
 for x,y,h in cases:
  u.mem_write(desc,struct.pack('>IIiii',src1,src2,x,y,h))
  u.mem_write(chunky,blank);u.mem_write(planar-16,b'Z'*16+base+b'Z'*16)
  call(cs if kind<8 else cc,chunky,lut);call(ps if kind<8 else pc,planar,lut)
  rgb=bytes(u.mem_read(chunky,64000));expected=bytearray(base)
  for yy in range(max(0,y),min(200,y+h)):
   for xx in range(max(0,x),min(320,x+64)):
    value=rgb[yy*320+xx];mask=1<<(7-xx%8);off=yy*40+xx//8
    for bit in range(8):
     at=bit*8000+off
     expected[at]=(expected[at]&~mask)|(mask if value&(1<<bit) else 0)
  assert bytes(u.mem_read(planar,64000))==expected,(kind,x,y,h)
  assert bytes(u.mem_read(planar-16,16))==b'Z'*16 and bytes(u.mem_read(planar+64000,16))==b'Z'*16
 print(kind,'PASS',flush=True)
report=dict(cases=len(cases)*9,opaque_black_and_transparency=True,all_HUD_LUTs=True,cockpit_LUT=True,edges_and_register_preservation=True)
(R/'analysis/planar-fast-overlay-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
