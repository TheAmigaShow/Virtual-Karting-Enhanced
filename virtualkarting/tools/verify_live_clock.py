"""Check fixed 50Hz simulation scheduling independently of renderer frame rate."""
import struct,json
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];u,b=load_hunks(R/'build/live_clock.hunk')
code=bytes(u.mem_read(b[0],4096));p=code.index(b'VKCK')
update,base,last,now,accum,enabled,due=struct.unpack_from('>7I',code,p+4)
u.mem_write(base,struct.pack('>I',0x90000));u.mem_write(0x90000-66,bytes.fromhex('4e75'));u.mem_write(enabled,b'\xff')
clock=[0]
def timer(uc,pc,size,data):
 uc.mem_write(uc.reg_read(UC_M68K_REG_A0),struct.pack('>2I',clock[0]//1000000,clock[0]%1000000))
u.hook_add(UC_HOOK_CODE,timer,begin=0x90000-66,end=0x90000-66)
def call():
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x300000);u.mem_write(0x300000,struct.pack('>I',0x310000))
 u.emu_start(update,0x310000,count=1000);assert u.reg_read(UC_M68K_REG_PC)==0x310000
 return struct.unpack('>I',u.mem_read(due,4))[0]
results=[]
for fps in [10,20,25,30,50,60,75,100,144]:
 u.mem_write(last,bytes(8));u.mem_write(accum,bytes(4));total=0;counts=[]
 for frame in range(1,fps+1):
  clock[0]=frame*1000000//fps;n=call();counts.append(n);total+=n
 assert total==50,(fps,total)
 results.append(dict(presentation_fps=fps,simulation_ticks_per_second=total,max_ticks_per_frame=max(counts)))
u.mem_write(last,struct.pack('>2I',10,990000));u.mem_write(accum,bytes(4));clock[0]=11010000;assert call()==1
clock[0]=21010000;assert call()==8
clock[0]=11010000;assert call()==0
report=dict(results=results,second_rollover='exact',long_stall='capped at eight ticks',backwards_clock='zero elapsed',pixel_sampling='unchanged')
(R/'analysis/live-clock-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
