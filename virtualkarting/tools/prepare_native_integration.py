"""Prepare native AGA integration test: fixed scene + actual sprite payloads.
Ground perspective is resampled by the assembled 1x1 samplers. Sky remains
original artwork enlarged 2x. HUD is the captured state; cockpit follows the
controlled original-input replay. This is NOT a playable full game.
"""
from pathlib import Path
import struct,json
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];S=R/'analysis/winuae-state'
ram=(S/'CRAM.bin').read_bytes();fast=(S/'A3K2.bin').read_bytes();base=0xfee7008
read=lambda addr,n:fast[addr-0x8000000:addr-0x8000000+n]
long=lambda addr:struct.unpack('>I',read(addr,4))[0]
camera=read(base+0x8494,20);horizon=struct.unpack_from('>i',camera)[0]
texture=read(long(base+0xc83e),0x90000);trig=read(long(base+0xc864),0x4000)
u,b=load_hunks(R/'build/row1x1.hunk');row=struct.unpack('>I',u.mem_read(b[0],4))[0]
v,bs=load_hunks(R/'build/span1x1.hunk');u.mem_write(0x80000,bytes(v.mem_read(bs[0],4096)));span=struct.unpack('>I',v.mem_read(bs[0]+4,4))[0]-bs[0]+0x80000
u.mem_write(0x100000,texture);u.mem_write(0x200000,trig);u.mem_write(0x280000,camera)
def call(pc):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x300000);u.mem_write(0x300000,struct.pack('>I',0x310000));u.emu_start(pc,0x310000,count=30000);assert u.reg_read(UC_M68K_REG_PC)==0x310000
raw=(R/'analysis/winuae-replayed-frame.buffer').read_bytes();frame=bytearray(64000)
for y in range(200):
 y2=-98+y
 if y2<2*horizon:
  u.reg_write(UC_M68K_REG_A0,0x280000);u.reg_write(UC_M68K_REG_A1,0x200000);u.reg_write(UC_M68K_REG_D0,y2&0xffffffff);call(row)
  u.reg_write(UC_M68K_REG_A0,0x290000);u.reg_write(UC_M68K_REG_A1,0x100000);call(span);line=bytes(u.mem_read(0x290000,320))
 else:line=bytes(raw[(y//2)*256+48+x//2] for x in range(320))
 frame[(199-y)*320:(200-y)*320]=line
chip=(S/'CHIP.bin').read_bytes();cop=struct.unpack_from('>I',chip,0x84)[0];regs={}
for p in range(cop,cop+0x13c,4):
 a,v=struct.unpack_from('>HH',ram,p)
 if not a&1:regs[a]=v
colors=[]
def idx(rgb):
 if rgb not in colors:colors.append(rgb)
 return colors.index(rgb)
def rgb(v):return bytes([((v>>8)&15)*17,((v>>4)&15)*17,(v&15)*17])
track=(R/'analysis/candidate-palette.rgb').read_bytes();mapping=bytes(idx(track[p:p+3]) for p in range(0,768,3))
hudlut=b''.join(bytes([0]+[idx(rgb(regs[0x1a0+(n&6)*4+k*2])) for k in range(1,4)]+[0]*12) for n in range(8))
cpregs={};cop2=struct.unpack_from('>I',chip,0x88)[0]
for p in range(cop2,cop2+0x2000,4):
 a,v=struct.unpack_from('>HH',ram,p)
 if (a,v)==(0xffff,0xfffe):break
 if not a&1:cpregs[a]=v
cockpitlut=bytes([0]+[idx(rgb(cpregs[0x1a0+k*2])) for k in range(1,16)])
assert len(colors)<=256
palette=b''.join(colors)+bytes((256-len(colors))*3)
ASSET_BASE=0x122f0;ASSET_END=0x2e430
assets=ram[ASSET_BASE:ASSET_END]
heads=[(regs[0x120+n*4]<<16)|regs[0x122+n*4] for n in range(8)]
(R/'build/integration-heads.bin').write_bytes(struct.pack('>8I',*(p-ASSET_BASE for p in heads)))
(R/'build/integration-assets.bin').write_bytes(assets)
(R/'build/integration-background.bin').write_bytes(bytes(mapping[v] for v in frame))
(R/'build/integration-hud-lut.bin').write_bytes(hudlut);(R/'build/integration-cockpit-lut.bin').write_bytes(cockpitlut)
(R/'build/integration-palette.rgb').write_bytes(palette)
sequence=json.loads((R/'analysis/cockpit-control-sequence.json').read_text());pack=bytearray()
for entry in sequence:
 pairs={d['pair']:d for d in entry['pairs']}
 for n in range(3):
  d=pairs.get(n)
  pack+=struct.pack('>IIiii',int(d['even'],16)-ASSET_BASE,int(d['odd'],16)-ASSET_BASE,d['x'],d['y'],d['rows']) if d else bytes(20)
(R/'build/integration-frames.bin').write_bytes(pack)
# AGA high/low nibbles for the joint 24-bit palette.
copper=bytearray()
for bank in range(8):
 for low in (False,True):
  copper+=struct.pack('>HH',0x106,(bank<<13)|(0x200 if low else 0))
  for n in range(32):
   r,g,b=palette[(bank*32+n)*3:(bank*32+n)*3+3];v=((r&15)<<8)|((g&15)<<4)|(b&15) if low else ((r>>4)<<8)|((g>>4)<<4)|(b>>4)
   copper+=struct.pack('>HH',0x180+n*2,v)
(R/'build/integration-palette.copper').write_bytes(copper)
(R/'analysis/native-integration-input.json').write_text(json.dumps({'palette_colors':len(colors),'frames':len(sequence),'asset_base':ASSET_BASE,'asset_bytes':len(assets),'hud_heads':heads,'scope':__doc__},indent=2)+'\n')
print('Prepared',len(sequence),'cockpit replay frames,',len(colors),'palette colors.')
