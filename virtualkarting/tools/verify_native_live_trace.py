"""Replay real native keyboard traces through the shipped executable's machine code.
Checks native physics state and final output, with custom registers unmapped.
"""
import sys,struct,json,hashlib
from pathlib import Path
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
mode='RTG' if '--rtg' in sys.argv else 'AGA'
flyover='--flyover' in sys.argv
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
for i in range(count):
 record=trace[4+i*size:4+(i+1)*size]
 flags=record[20:24];seen.add(tuple(flags));u.mem_write(keys,flags)
 u.mem_write(frame_number,record[36:40]);u.mem_write(due,record[40:44] if size==44 else struct.pack('>I',1));call(render)
 actual=bytes(u.mem_read(trace_count+4+i*44,size))
 assert actual==record,(i,actual.hex(),record.hex())
 records.append(struct.unpack_from('>3i',record,24))
raw=bytes(u.mem_read(chunky,64000))
if mode=='AGA':
 expected=bytearray(64000)
 for plane in range(8):
  for i in range(8000):expected[plane*8000+i]=sum(((raw[i*8+k]>>plane)&1)<<(7-k) for k in range(8))
 assert (folder/'race-replay.planar').read_bytes()==expected
else:
 assert (folder/'live-rtg.chunky').read_bytes()==raw
 assert struct.unpack('>2I',(folder/'rtg-status.bin').read_bytes())==(0,64000)
assert (255,0,255,0) in seen and (255,0,0,255) in seen and (0,255,0,0) in seen
assert min(r[0] for r in records)<0<max(r[0] for r in records)
if flyover:
 active=struct.unpack_from('>I',code,code.index(b'VKFO')+4)[0]
 assert u.mem_read(active,1)==b'\0', 'Flyover did not hand off to race'
assert (folder/'display-returned.txt').read_text().strip()=='returned'
report=dict(mode=mode,native_frames=count,keyboard_states=[list(k) for k in sorted(seen)],native_trace='exact CPU replay',final_output='exact',hardware_unmapped=True,returned_to_dos=True,frame_sha256=hashlib.sha256(raw).hexdigest())
(R/f'analysis/native-{"flyover" if flyover else "live"}-{mode.lower()}-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
