from pathlib import Path
import struct,json
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for allocated in [False,True]:
 u,b=load_hunks(R/'build/rtg_player_assets.hunk',memory_size=0x1000000)
 op,close,layout,pixels,atlas,make=struct.unpack('>6I',u.mem_read(b[0],24));calls=[];E=0xe10000
 def put(a,v):u.mem_write(a,struct.pack('>I',v))
 def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def hook(u,pc,size,data):
  if pc==E-684:
   assert u.reg_read(UC_M68K_REG_D0)==368000
   assert u.reg_read(UC_M68K_REG_D1)==0x10001
   calls.append('allocate');u.reg_write(UC_M68K_REG_D0,0x300000 if allocated else 0)
  else:
   assert u.reg_read(UC_M68K_REG_A1)==0x300000;calls.append('free')
  sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
 for pc in [E-684,E-690]:u.hook_add(UC_HOOK_CODE,hook,begin=pc,end=pc)
 put(4,E)
 def call(fn,args=[]):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xf00000)
  u.mem_write(0xf00000,struct.pack('>'+str(len(args)+1)+'I',0xf10000,*args))
  u.emu_start(fn,0xf10000,count=150000000);assert u.reg_read(UC_M68K_REG_PC)==0xf10000
  return u.reg_read(UC_M68K_REG_D0)
 assert call(make,[layout,854,480])==1
 assert bool(call(op))==allocated
 assert rd(pixels)==(0x300000 if allocated else 0)
 call(close);call(close);assert rd(pixels)==0
 assert calls==(['allocate','free'] if allocated else ['allocate'])
 reports.append(dict(allocation_succeeded=allocated,cleanup_idempotent=True,fast_ram=True))
(R/'analysis/rtg-player-assets-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('Player Fast RAM allocation failure/success and repeated cleanup PASS')
