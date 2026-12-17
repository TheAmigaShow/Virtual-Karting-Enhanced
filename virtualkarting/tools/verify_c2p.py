"""Compare assembled upstream Kalms converter with independent pixel/plane oracle."""
from pathlib import Path
import struct,random,argparse
parser=argparse.ArgumentParser();parser.add_argument("--frame");args=parser.parse_args()
from unicorn import *
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1]
from cpu_hunks import load_hunks
u,bases=load_hunks(R/'build/c2p_harness.hunk')
init,convert=struct.unpack('>II',u.mem_read(bases[0],8))
STOP=0x80000;STACK=0x90000;SRC=0x100000;DST=0x200000;W=320;H=200;SIZE=W*H

def run(pc):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK);u.mem_write(STACK,struct.pack('>I',STOP));u.emu_start(pc,STOP,count=20000000)
 assert u.reg_read(UC_M68K_REG_PC)==STOP
u.reg_write(UC_M68K_REG_D0,W);u.reg_write(UC_M68K_REG_D1,H);u.reg_write(UC_M68K_REG_D3,0);run(init)
randomizer=random.Random(1059)
cases={'all_indices':bytes(range(256))*250,'random':randomizer.randbytes(SIZE),'track0':(R/'analysis/track0.decoded.bin').read_bytes()[:SIZE]}
if args.frame:cases={"composited":Path(args.frame).read_bytes()}
for name,chunky in cases.items():
 assert len(chunky)==SIZE
 u.mem_write(SRC,chunky+bytes(32));u.mem_write(DST-16,b'\xa5'*(SIZE+32));u.reg_write(UC_M68K_REG_A0,SRC);u.reg_write(UC_M68K_REG_A1,DST);run(convert)
 got=bytes(u.mem_read(DST,SIZE));expected=bytearray(SIZE)
 for x,v in enumerate(chunky):
  for plane in range(8):expected[plane*(SIZE//8)+x//8]|=((v>>plane)&1)<<(7-x%8)
 assert got==expected,name
 assert bytes(u.mem_read(DST-16,16))==b'\xa5'*16 and bytes(u.mem_read(DST+SIZE,16))==b'\xa5'*16
 print(f'PASS: Kalms c2p1x1_8_c5_030 {W}x{H}: {name}; all pixels/planes and output guards match.')
 if name in ['track0','composited']:(R/f'build/{name}.c2p.planar').write_bytes(got)
