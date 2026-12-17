"""Replay the captured game's frame renderer and record actual drawing calls.
CPU-only replay: does not emulate device timing or execute the live game loop.
"""
from pathlib import Path
import json,struct,collections,argparse
parser=argparse.ArgumentParser();parser.add_argument("--snapshot",default="emulation/runtime/game-memory.bin");parser.add_argument("--prefix",default="");args=parser.parse_args()
from unicorn import *
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1]
mem=(R/args.snapshot).read_bytes()
base=json.loads((R/'analysis/runtime-main-base.json').read_text())['main_base']
meta=json.loads((R/'analysis/unpacked.json').read_text())
raw=(R/'analysis/unpacked.hunk00.bin').read_bytes()
bases={0:base}
for group in meta[0]['relocations']:
 votes=collections.Counter((struct.unpack_from('>I',mem,base+off)[0]-struct.unpack_from('>I',raw,off)[0])&0xffffffff for off in group['offsets'])
 bases[group['target']]=votes.most_common(1)[0][0]
(R/f'analysis/{args.prefix}runtime-hunk-bases.json').write_text(json.dumps(bases,indent=2)+'\n')
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68030);u.mem_map(0,0x1000000);u.mem_write(0,mem)
STOP=0x9e0000;STACK=0x9d0000
u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x9c0000)
u.mem_write(bases[20]+8,struct.pack('>I',STACK));u.mem_write(STACK,struct.pack('>I',STOP))
events=[];sprites=[]
entries={0xc410:'frame',0xc248:'background',0xc7e4:'perspective',0xc96c:'affine',0xe50c:'affine cropped',0xf1a4:'perspective objects',0xeaf0:'affine objects',0xec92:'overlay',0x123ac:'scaled image'}
def hook(u,address,size,data):
 off=address-base
 if off in entries:
  events.append({'offset':hex(off),'name':entries[off]})
  if off==0x123ac:
   state=bytes(u.mem_read(base+0x12664,0x54));sprites.append({'state':state.hex()})
u.hook_add(UC_HOOK_CODE,hook,begin=base,end=base+len(raw))
u.emu_start(base+0xc410,STOP,count=3000000)
report={'returned':u.reg_read(UC_M68K_REG_PC)==STOP,'pc':hex(u.reg_read(UC_M68K_REG_PC)),'events':events,'sprites':sprites}
(R/f'analysis/{args.prefix}frame-trace.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report)[:6000])
assert report['returned']
buf=struct.unpack('>I',u.mem_read(base+0x7146,4))[0]
(R/f'analysis/{args.prefix}replayed-frame.buffer').write_bytes(u.mem_read(buf,25600))
