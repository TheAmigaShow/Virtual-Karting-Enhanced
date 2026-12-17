"""Check timing banks, second rollover, disabled clock and flyover exclusion."""
from pathlib import Path
import struct,subprocess
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
source="""        section code,code
        dc.l profile_begin,profile_mark,profile_data,clock_enabled,session_phase,flyover_active,resolution_requested,profile_render_mark,profile_render_data,profile_display_mark,profile_display_data,profile_display_no_overlay
        include 'frame_profile.s'
clock_base: dc.l $e10000
clock_enabled: dc.b 1
flyover_active: dc.b 0
resolution_requested: dc.b 0
        even
session_phase: dc.l 3
"""
(R/'work/profile-test.s').write_text(source)
subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-kick1hunks','-Iprototype','-o','build/profile-test','work/profile-test.s'],cwd=R,check=True)
u,b=load_hunks(R/'build/profile-test',memory_size=0x1000000)
begin,mark,data,enabled,phase,fly,res,submark,subdata,displaymark,displaydata,nooverlay=struct.unpack('>12I',u.mem_read(b[0],48));now=[1999990]
def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
def timer(uc,pc,size,unused):
 a=u.reg_read(UC_M68K_REG_A0);put(a,now[0]//1000000);put(a+4,now[0]%1000000)
 sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,struct.unpack('>I',u.mem_read(sp,4))[0]);u.reg_write(UC_M68K_REG_A7,sp+4)
u.hook_add(UC_HOOK_CODE,timer,begin=0xe10000-66,end=0xe10000-66)
def call(pc,d0=0):
 u.reg_write(UC_M68K_REG_D0,d0);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
 u.emu_start(pc,0xef1000,count=10000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
for mode in [0,1]:
 u.mem_write(res,bytes([mode]));call(begin)
 for i,delta in enumerate([100,200,300,400]):now[0]+=delta;call(mark,i)
assert struct.unpack('>10I',u.mem_read(data+8,40))==(1,100,200,300,400)*2
for addr,value in [(enabled,0),(fly,1)]:
 u.mem_write(enabled,b'\1');u.mem_write(addr,bytes([value]));call(begin)
 for i in range(4):now[0]+=100;call(mark,i)
assert struct.unpack('>10I',u.mem_read(data+8,40))==(1,100,200,300,400)*2
print('Timing banks, rollover and exclusions PASS')

u.mem_write(enabled,b'\1');u.mem_write(fly,b'\0');u.mem_write(res,b'\0');call(begin)
for i in range(5):now[0]+=10;call(submark,i)
assert struct.unpack('>12I',u.mem_read(subdata+8,48))==(1,10,10,10,10,10,0,0,0,0,0,0)
print('Render substages PASS')

# Display start shares the outer audio/palette boundary; full/RTG has no overlay.
for mode in [0,1]:
 u.mem_write(res,bytes([mode]));call(begin)
 now[0]+=11;call(mark,0);now[0]+=13;call(mark,1)
 now[0]+=101;call(displaymark,0)
 if mode:now[0]+=203;call(displaymark,1)
 else:call(nooverlay)
assert struct.unpack('>6I',u.mem_read(displaydata+8,24))==(1,101,0,1,101,203)
# Inactive profile must not change either display bank.
u.mem_write(enabled,b'\0');call(begin);call(displaymark,0);call(displaymark,1);call(nooverlay)
assert struct.unpack('>6I',u.mem_read(displaydata+8,24))==(1,101,0,1,101,203)
print('Display split, no-overlay counts and exclusions PASS')
