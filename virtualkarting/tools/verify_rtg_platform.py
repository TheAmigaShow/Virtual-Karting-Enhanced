from pathlib import Path
import struct,json
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for w,h,depth,available,foreign,alloc in [(640,480,8,1,1,1),(854,480,8,1,0,1),(1920,1080,8,1,1,1),(640,480,8,1,1,0),(320,200,8,1,1,1),(640,480,16,1,1,1),(640,480,32,1,1,1),(640,480,8,0,1,1)]:
 u,b=load_hunks(R/'build/rtg_platform.hunk',memory_size=0x1000000)
 request,filterpc,op,close,width,height,surface,layout,gfx,info=struct.unpack('>10I',u.mem_read(b[0]+4,40))
 E,G=0xe10000,0xe20000;calls=[]
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def reg(r):return u.reg_read(r)
 def hook(u,pc,size,data):
  ret=0
  if pc==G-756:
   u.mem_write(info,bytes(128))
   if reg(UC_M68K_REG_D1)==0x80000000:
    u.mem_write(info+16,struct.pack('>H',0 if available else 1));put(info+18,0x80000000 if foreign else 0)
   else:
    u.mem_write(info+16,struct.pack('>H',depth));u.mem_write(info+26,struct.pack('>4H',0,0,w-1,h-1))
   ret=128
  elif pc==E-684:
   assert reg(UC_M68K_REG_D0)==((w+15)&~15)*h
   assert reg(UC_M68K_REG_D1)==0x10005
   ret=0x900000 if alloc else 0;calls.append('alloc')
  elif pc==E-690:
   assert reg(UC_M68K_REG_A1)==0x900000;calls.append('free')
  else:raise AssertionError(hex(pc))
  u.reg_write(UC_M68K_REG_D0,ret);sp=reg(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
 for pc in [G-756,E-684,E-690]:u.hook_add(UC_HOOK_CODE,hook,begin=pc,end=pc)
 def call(fn):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
  u.emu_start(fn,0xef1000,count=1000000);assert reg(UC_M68K_REG_PC)==0xef1000
  return reg(UC_M68K_REG_D0)
 put(4,E);put(gfx,G);u.reg_write(UC_M68K_REG_A1,0x50001000)
 accepted=bool(call(filterpc));assert accepted==(available and depth==8 and (h>=240 or (w==320 and h==200)))
 if accepted:
  put(width,w);put(height,h);assert bool(call(op))==bool(alloc)
  assert rd(surface)==(0x900000 if alloc else 0)
  call(close);call(close);assert rd(surface)==0
  assert calls==(['alloc','free'] if alloc else ['alloc'])
 reports.append(dict(width=w,height=h,depth=depth,available=available,foreign=foreign,allocation=alloc,accepted=accepted,passed=True))
(R/'analysis/rtg-platform-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('Mode filters, allocation failure and idempotent cleanup PASS')
