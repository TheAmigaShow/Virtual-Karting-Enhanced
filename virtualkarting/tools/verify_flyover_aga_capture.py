"""Replay real native keyboard traces through the shipped executable's machine code.
Checks native physics state and final output, with custom registers unmapped.
"""
import sys,struct,json,hashlib
from pathlib import Path
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
mode='AGA'
flyover=True
folder=R/f'emulation/dh0/{"Flyover" if flyover else "Live"}{mode}'
trace=(folder/'live-trace.bin').read_bytes();count=struct.unpack_from('>I',trace)[0]
size=(len(trace)-4)//count
assert size in (40,44) and len(trace)==4+count*size and count>20
u,bases=load_hunks(R/f'build/VK-{"Flyover" if flyover else "Live"}-{mode}',memory_size=0x1000000 if flyover else 0x400000)
if flyover:
 u.mem_unmap(0xbfd000,0x3000)
 u.mem_unmap(0xdff000,0x1000)
code=bytes(u.mem_read(bases[0],0x10000));at=code.index(b'VKAP')
setup,render,keys,chunky,frame_number,trace_count,due=struct.unpack_from('>7I',code,at+4)
STACK,STOP=(0xef0000,0xef1000) if flyover else (0x3f0000,0x3f1000)

def call(pc):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK);u.mem_write(STACK,struct.pack('>I',STOP))
 u.emu_start(pc,STOP,count=4000000)
 assert u.reg_read(UC_M68K_REG_PC)==STOP,(hex(pc),hex(u.reg_read(UC_M68K_REG_PC)))
 assert u.reg_read(UC_M68K_REG_A7)==STACK+4
call(setup)
seen=set();records=[]
import subprocess
observed=subprocess.check_output(['convert',str(R/'emulation/runtime/VK-Flyover-AGA-20.png'),'-crop','640x400+192+128','+repage','-sample','320x200','-depth','8','rgb:-']);pal=(R/'build/integration-palette.rgb').read_bytes();best=(192001,None,None);ticks=0
for i in range(count):
 record=trace[4+i*size:4+(i+1)*size]
 flags=record[20:24];seen.add(tuple(flags));u.mem_write(keys,flags)
 u.mem_write(frame_number,record[36:40]);u.mem_write(due,record[40:44] if size==44 else struct.pack('>I',1));call(render)
 actual=bytes(u.mem_read(trace_count+4+i*44,size))
 assert actual==record,(i,actual.hex(),record.hex())
 records.append(struct.unpack_from('>3i',record,24))
 ticks+=struct.unpack_from('>I',record,40)[0]
 if 700<=ticks<=1150:
  raw=bytes(u.mem_read(chunky,64000));rgb=b''.join(pal[v*3:v*3+3] for v in raw)
  diff=sum(a!=b for a,b in zip(rgb,observed))
  if diff<best[0]:best=(diff,i,rgb)
 if ticks>1150:break

report=dict(capture='VK-Flyover-AGA-20.png',matched_frame=best[1],rgb_byte_differences=best[0],pixels=64000)
(R/'analysis/native-flyover-aga-capture.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
assert best[0]==0, report
