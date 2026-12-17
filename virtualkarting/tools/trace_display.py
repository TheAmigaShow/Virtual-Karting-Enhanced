"""Run display initialization after reproducing observed startup self-modifications.
Captures CPU writes only. Does not emulate Copper timing or the AGA display.
"""
from pathlib import Path
import json,struct
from unicorn import *
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];OUT=R/'analysis'
meta=json.loads((OUT/'unpacked.json').read_text())
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68020);u.mem_map(0,0x1000000)
bases={};p=0x100000
for h in meta:
 bases[h['index']]=p;p=(p+h['size']+4095)&~4095
for h in meta:
 b=bytearray((OUT/f"unpacked.hunk{h['index']:02}.bin").read_bytes())
 for g in h['relocations']:
  for x in g['offsets']:struct.pack_into('>I',b,x,(struct.unpack_from('>I',b,x)[0]+bases[g['target']])&0xffffffff)
 if b:u.mem_write(bases[h['index']],bytes(b))
# Execute original startup writes at hunk0 $30e..$328 rather than substitute guessed values.
u.emu_start(bases[0]+0x30e,bases[0]+0x328,count=100)
assert bytes(u.mem_read(bases[22]+0x7a,4))==bytes.fromhex('00df9f84')
assert bytes(u.mem_read(bases[22]+0x80,2))==bytes.fromhex('270f')
# Both routines return via the game's explicit continuation stack in hunk20+$8.
STOP=0x80000;STACK=0x90000

def run(offset):
 u.mem_write(bases[20]+8,struct.pack('>I',STACK));u.mem_write(STACK,struct.pack('>I',STOP))
 u.emu_start(bases[22]+offset,STOP,count=1000000)
 assert u.reg_read(UC_M68K_REG_PC)==STOP
run(0)
for i,pattern in enumerate([0x55,0x33,0x0f]):assert bytes(u.mem_read(bases[23]+i*0x6400,0x6400))==bytes([pattern])*0x6400
writes=[]
u.hook_add(UC_HOOK_MEM_WRITE,lambda u,t,a,s,v,d:writes.append({'register':f'{a:06x}','size':s,'value':f'{v:0{s*2}x}'}),begin=0xdff000,end=0xdff1ff)
u.reg_write(UC_M68K_REG_D0,bases[1]+0x10);u.reg_write(UC_M68K_REG_D1,0);u.reg_write(UC_M68K_REG_D2,0)
run(0x78)
copper=bytes(u.mem_read(bases[24],0x884));(OUT/'gameplay-copper.bin').write_bytes(copper)
report={'note':'CPU-level display setup; frame buffer uses controlled input base; not full gameplay execution','bases':bases,'writes':writes}
(OUT/'display-trace.json').write_text(json.dumps(report,indent=2)+'\n')
for w in writes:print(w)
print('PASS: startup self-modification, patterned planes, and display setup executed.')
