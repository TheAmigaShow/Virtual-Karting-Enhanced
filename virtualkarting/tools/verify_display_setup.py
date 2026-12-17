"""Exercise assembled requester routing, cancellation, mode filtering and IO."""
from pathlib import Path
import struct,json,hashlib
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for choice,cancel,fault in [(0,False,None),(1,False,None),(2,False,None),(3,True,None),(3,False,None),(1,False,'write'),(3,False,'asl')]:
 u,b=load_hunks(R/'build/VK-Display-Setup')
 code=bytes(u.mem_read(b[0],4096));start,filterpc,config,gfx,info=struct.unpack_from('>5I',code,code.index(b'VKDR')+4)
 E,I,D,A,G=0x300000,0x310000,0x320000,0x330000,0x340000
 PROC,REQ=0x350000,0x351000
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def reg(r):return u.reg_read(r)
 put(4,E);put(PROC+172,1);put(REQ,0x50001000)
 written=[];requests=[];closed=[]
 def hook(u,pc,size,data):
  base,off=next((v,pc-v) for v in [E,I,D,A,G] if v-1000<=pc<v)
  result=0
  if base==E:
   if off==-294:result=PROC
   elif off==-552:
    name=bytes(u.mem_read(reg(UC_M68K_REG_A1),40)).split(b'\0')[0]
    result={b'dos.library':D,b'intuition.library':I,b'asl.library':0 if fault=='asl' else A,b'graphics.library':G}[name]
   elif off==-414:closed.append(reg(UC_M68K_REG_A1))
   else:raise AssertionError(off)
  elif base==I:
   assert off==-588;requests.append(reg(UC_M68K_REG_A1));result=choice if len(requests)==1 else 1
  elif base==A:
   if off==-48:result=REQ
   elif off==-60:result=not cancel
   elif off==-54:assert reg(UC_M68K_REG_A0)==REQ
   else:raise AssertionError(off)
  elif base==G:
   assert off==-756
   u.mem_write(info,bytes(128))
   if reg(UC_M68K_REG_D1)==0x80001000:
    u.mem_write(info+16,struct.pack('>H',8));u.mem_write(info+26,struct.pack('>4H',0,0,853,479))
   result=128
  else:
   if off==-30:result=123
   elif off==-48:
    written.append(bytes(u.mem_read(reg(UC_M68K_REG_D2),reg(UC_M68K_REG_D3))));result=5 if fault=='write' else 32
   elif off==-36:result=1
   else:raise AssertionError(off)
  u.reg_write(UC_M68K_REG_D0,int(result));sp=reg(UC_M68K_REG_A7)
  u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
 for base in [E,I,D,A,G]:u.hook_add(UC_HOOK_CODE,hook,begin=base-1000,end=base-1)
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3e0000);put(0x3e0000,0x3f0000)
 u.emu_start(start,0x3f0000,count=100000)
 assert reg(UC_M68K_REG_PC)==0x3f0000
 assert reg(UC_M68K_REG_D0)==(20 if fault else 0)
 assert len(written)==int(choice!=0 and not cancel and fault!='asl')
 if written and not fault:
  v=struct.unpack('>8I',written[0]);assert v[:3]==(0x564b444d,1,choice-1)
  assert v[4:]==((854,480,8,0) if choice==3 else (320,200,8,50 if choice==1 else 60))
 assert I in closed and D in closed
 reports.append(dict(choice=choice,cancel=cancel,fault=fault,passed=True))
report=dict(sha256=hashlib.sha256((R/'build/VK-Display-Setup').read_bytes()).hexdigest(),cases=reports,scope='68030 assembled code with OS stubs; not native GUI validation')
(R/'analysis/display-setup-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
