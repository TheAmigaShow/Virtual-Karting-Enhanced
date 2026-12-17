"""Replay original frame drawing from the user's WinUAE state RAM blocks."""
from pathlib import Path
import json,struct,collections
from unicorn import *
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];S=R/'analysis/winuae-state'
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68030)
u.mem_map(0,0x200000);u.mem_write(0,(S/'CRAM.bin').read_bytes())
for name,start in [('A3K2',0x8000000),('ZRAM',0x10000000)]:
 data=(S/(name+'.bin')).read_bytes();u.mem_map(start,len(data));u.mem_write(start,data)
raw=(R/'analysis/unpacked.hunk00.bin').read_bytes();pat=raw[0xa0:0xb2]
data=(S/'A3K2.bin').read_bytes();offset=0;candidates=[]
while (offset:=data.find(pat,offset))>=0:
 main=0x8000000+offset-0xa0
 if struct.unpack('>I',u.mem_read(main+0xb4,4))[0]==main+0xc08:candidates.append(main)
 offset+=1
assert len(candidates)==1,candidates
base=candidates[0];bases={0:base};meta=json.loads((R/'analysis/unpacked.json').read_text())
for g in meta[0]['relocations']:
 votes=collections.Counter((struct.unpack('>I',u.mem_read(base+off,4))[0]-struct.unpack_from('>I',raw,off)[0])&0xffffffff for off in g['offsets'])
 bases[g['target']]=votes.most_common(1)[0][0]
STOP=0x300000;STACK=0x310000;u.mem_map(STOP,0x20000)
u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK+0x8000)
u.mem_write(bases[20]+8,struct.pack('>I',STACK));u.mem_write(STACK,struct.pack('>I',STOP))
events=[];sprites=[]
entries={0xc410:'frame',0xc248:'background',0xc7e4:'perspective',0xc96c:'affine',0xe50c:'affine cropped',0xf1a4:'perspective objects',0xeaf0:'affine objects',0xec92:'overlay',0x123ac:'scaled image'}
def hook(u,address,size,data):
 off=address-base
 if off in entries:
  events.append({'offset':hex(off),'name':entries[off]})
  if off==0x123ac:sprites.append({'state':bytes(u.mem_read(base+0x12664,84)).hex()})
trace_hook_handle=u.hook_add(UC_HOOK_CODE,hook,begin=base,end=base+len(raw))
u.emu_start(base+0xc410,STOP,count=10000000)
report={'main_base':hex(base),'returned':u.reg_read(UC_M68K_REG_PC)==STOP,'pc':hex(u.reg_read(UC_M68K_REG_PC)),'events':events,'sprites':sprites,'hunk_bases':{str(k):hex(v) for k,v in bases.items()}}
(R/'analysis/winuae-frame-trace.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['sprites','events','hunk_bases']}));print(collections.Counter(e['name'] for e in events))
assert report['returned']
buf=struct.unpack('>I',u.mem_read(base+0x7146,4))[0];frame=bytes(u.mem_read(buf,25600));(R/'analysis/winuae-replayed-frame.buffer').write_bytes(frame)
palette=(R/'analysis/candidate-palette.rgb').read_bytes()
pixels=bytes(frame[y*256+48+x] for y in range(99,-1,-1) for x in range(160))
(R/'analysis/winuae-replayed-frame.ppm').write_bytes(b'P6\n160 100\n255\n'+b''.join(palette[v*3:v*3+3] for v in pixels))
