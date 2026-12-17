"""Audit original state-reset stages in the relocated native engine."""
import struct,json
from pathlib import Path
from unicorn import UC_HOOK_MEM_INVALID
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
u,b=load_hunks(R/'build/VK-Live-AGA',memory_size=0x1000000)
u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
code=bytes(u.mem_read(b[0],65536));setup,render,keys,dst,frame,trace,due=struct.unpack_from('>7I',code,code.index(b'VKAP')+4)
_,cfg,main,_=struct.unpack_from('>4I',code,code.index(b'VKAF')+4)
def read(a):return struct.unpack('>I',u.mem_read(a,4))[0]
def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
def invalid(uc,kind,addr,size,value,data):print('INVALID',hex(addr),'pc',hex(u.reg_read(UC_M68K_REG_PC)-main),flush=True);return False
u.hook_add(UC_HOOK_MEM_INVALID,invalid)
def native(pc):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
 u.emu_start(pc,0xef1000,count=4000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
native(setup)
slot=read(main+0x7b22)
def original(start,stop=None):
 old=read(slot);put(slot,0xef8000);put(0xef8000,0xef1000)
 u.reg_write(UC_M68K_REG_A7,0xef0000)
 u.emu_start(main+start,main+stop if stop else 0xef1000,count=5000000)
 assert u.reg_read(UC_M68K_REG_PC)==(main+stop if stop else 0xef1000),hex(u.reg_read(UC_M68K_REG_PC)-main)
 put(slot,old)
fields=[0x7618,0x75f0,0x7608,0x9460,0x8350,0x8358,0x835c,0x941c,0x943c,0x93d8]
print('before',{hex(x):hex(read(main+x)) for x in fields},flush=True)
original(0x6e82,0x6f52)
print('reset counters',flush=True)
original(0x77de)
print('reset player',{hex(x):hex(read(main+x)) for x in fields},flush=True)
original(0x53c0,0x57a4)
print('reset opponents',flush=True)
put(due,1);u.mem_write(keys,b'\xff\0\0\0')
for i in range(180):
 native(render)
 if i in [0,148,149,150,179]:print('tick',i,'countdown',hex(read(main+0x9460)),'speed',read(main+0x943c),'timer',read(main+0x7608),flush=True)
