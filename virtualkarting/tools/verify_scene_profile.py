"""Scene accounting, timer rollover, exclusions and exact division replay."""
from pathlib import Path
import struct,json,random,hashlib
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
g=Game('VK-Scene-AGA');u=g.u;code=bytes(u.mem_read(0x10000,65536));api=struct.unpack_from('>27I',code,code.index(b'VKSP')+4)
now=[(1<<32)-20]
g.put(api[9],0xe10000)
def timer(u,pc,size,data):
 a=u.reg_read(UC_M68K_REG_A0);g.put(a,now[0]//1000000);g.put(a+4,now[0]%1000000)
 sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,struct.unpack('>I',u.mem_read(sp,4))[0]);u.reg_write(UC_M68K_REG_A7,sp+4)
u.hook_add(UC_HOOK_CODE,timer,begin=0xe10000-66,end=0xe10000-66)
# End-to-end frame counters with all four banks and perspective snapshots.
for view in [0,1]:
 for mode in [0,1]:
  g.scene(1,1,view);u.mem_write(g.res[0],bytes([mode]));u.mem_write(api[8],b'\1');g.call(api[7]);u.mem_write(api[8],b'\0');g.call(g.render)
raw=bytes(u.mem_read(api[4],136));v=struct.unpack('>32I',raw[8:])
for bank in range(4):
 vals=v[bank*8:bank*8+8];assert vals[0]==1,vals
 if bank<2:assert vals[5]+vals[6]==(200 if bank==0 else 100),vals
 else:assert vals[5]==vals[6]==0,vals
# Inactive gameplay / flyover must leave all scene accounting untouched.
u.mem_write(api[10],b'\0');g.call(g.render);assert bytes(u.mem_read(api[4],136))==raw
u.mem_write(api[10],b'\xff');u.mem_write(g.fly,b'\xff');g.call(g.render);assert bytes(u.mem_read(api[4],136))==raw
# Explicit boundary test over unsigned microsecond rollover, stable register ABI.
u.mem_write(g.fly,b'\0');g.scene(1,1,0);u.mem_write(g.res[1],b'\0');u.mem_write(api[10],b'\xff')
# Obtain frame configuration a3 from normal renderer entry.
config=[0]
def begin_hook(u,pc,size,data):config[0]=u.reg_read(UC_M68K_REG_A3)
h=u.hook_add(UC_HOOK_CODE,begin_hook,begin=api[0],end=api[0]);g.call(g.render);u.hook_del(h)
u.mem_write(g.res[1],b'\0');u.mem_write(api[4]+8,bytes(128));u.reg_write(UC_M68K_REG_A3,config[0]);now[0]=(1<<32)-20;g.call(api[0]);now[0]+=100;u.reg_write(UC_M68K_REG_D6,120);g.call(api[1]);now[0]+=200;g.call(api[2]);now[0]+=300;g.call(api[3]);v=struct.unpack('>8I',u.mem_read(api[4]+8,32));assert v[:7]==(1,100,200,300,0,120,80),v
# Exact cloned division kernels vs independent signed truncation oracle,
# including negative quotients, zero-denominator replacement and large inputs.
rng=random.Random(1729);checks=0
for mode,kernel in enumerate([api[23],api[25]]):
 for _ in range(1200):
  horizon=rng.randint(-100,100);row=rng.randrange(-98,102,2 if mode else 1);height=rng.randint(-0x3fffffff,0x3fffffff)
  numerator=height if mode else 2*height;denom=(row//2-horizon) if mode else row-2*horizon
  if not denom:denom=1 if mode else 2
  expected=(abs(numerator)//abs(denom))*(-1 if (numerator<0)!=(denom<0) else 1)
  if not -(1<<31)<=expected<(1<<31):continue
  camera=0xed0000;g.put(camera,horizon);g.put(camera+12,height);u.reg_write(UC_M68K_REG_A0,camera);u.reg_write(UC_M68K_REG_D0,row&0xffffffff);g.call(kernel)
  assert u.reg_read(UC_M68K_REG_D3)==expected&0xffffffff,(mode,row,horizon,height,expected)
  checks+=1
# Benchmark complete, both banks, valid captured operands; output counts stable.
g.scene(1,1,0)
for mode in [0,1]:
 u.mem_write(g.res[0],bytes([mode]));u.mem_write(api[8],b'\1');g.call(api[7]);u.mem_write(api[8],b'\0');g.call(g.render)
u.mem_write(api[8],b'\1');u.reg_write(UC_M68K_REG_A7,0xef0000);g.put(0xef0000,0xef1000);u.emu_start(api[6],0xef1000,count=120000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
for bank in range(2):
 vals=struct.unpack('>13I',u.mem_read(api[5]+8+52*bank,52));assert vals[0]>0 and vals[3:5]==(1024,4) and vals[5:]==(0,)*8,vals
report=dict(binary_sha256=hashlib.sha256((R/'build/VK-Scene-AGA').read_bytes()).hexdigest(),division_oracle_cases=checks,scene_banks=True,rollover=True,inactive_and_flyover_excluded=True,postgame_benchmark=True)
(R/'analysis/scene-profile-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
