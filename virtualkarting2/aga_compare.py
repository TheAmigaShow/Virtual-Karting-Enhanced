"""Run both assembled displays, including C2P, in 68030 emulation."""
from pathlib import Path
import struct,hashlib,sys
from scenery import load_hunks
from unicorn.m68k_const import *
def frames(path):
 u,b=load_hunks(Path(path),memory_size=0xc00000)
 code=bytes(u.mem_read(b[0],65536))
 def tag(name,n):return struct.unpack_from('>'+str(n)+'I',code,code.index(name)+4)
 setup,step,paint,m,dst,keys,res,config,reset,handler,tab=tag(b'V2TK',11)
 start,ui,phase,main,kart,tr,q,pal,ptr,results=tag(b'V2UI',10)
 begin,tick,active,pending,finish=tag(b'V2FL',5)
 enabled,notice=tag(b'V2MP',2)
 req,cur=tag(b'V2TR',2)
 c2p,=tag(b'VKCP',1)
 site=code.index(bytes.fromhex('203c000001407264d24176006100'))+14
 init=b[0]+site+struct.unpack_from('>h',code,site)[0]
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xbf0000)
  u.mem_write(0xbf0000,struct.pack('>I',0xbf1000))
  try:u.emu_start(pc,0xbf1000,count=100000000)
  except:print('pc',hex(u.reg_read(UC_M68K_REG_PC)));raise
  assert u.reg_read(UC_M68K_REG_PC)==0xbf1000
 def key(k):
  for c in (k,k+128):
   u.mem_write(0xb00000,struct.pack('>IBBH',0,1,0,c))
   u.reg_write(UC_M68K_REG_A0,0xb00000);u.reg_write(UC_M68K_REG_A1,tab);call(handler)
 def frame(name):
  out=0x900000
  u.mem_write(out-64,b'!'*64128)
  u.reg_write(UC_M68K_REG_A0,dst);u.reg_write(UC_M68K_REG_A1,out)
  call(c2p)
  assert bytes(u.mem_read(out-64,64))==bytes(u.mem_read(out+64000,64))==b'!'*64
  return name,bytes(u.mem_read(out,64000))
 call(setup);call(start)
 for reg,val in [(UC_M68K_REG_D0,320),(UC_M68K_REG_D1,200),(UC_M68K_REG_D3,0)]:u.reg_write(reg,val)
 call(init);call(ui);yield frame('intro')
 key(68);call(ui);yield frame('menu')
 key(68);call(ui)
 for i in [1,0,2,3,4,5]:
  u.mem_write(req,bytes([i]));call(reset);assert u.mem_read(cur,1)[0]==i
  call(begin)
  for t in range(201):
   if t in [0,200]:
    for mode in [1,2]:
     key(mode);call(paint);yield frame(f'{i}-fly{t}-{mode}')
   call(tick)
  call(finish)
  for t in range(116):
   u.mem_write(keys,bytes([255,0,255 if t>58 else 0,0]))
   call(step)
   if t in (0,35,115):
    for mode in [1,2]:
     key(mode)
     for filt in (2,0,1):
      u.mem_write(enabled,bytes([filt]))
      u.mem_write(notice,bytes([0,1 if t==35 else 0]))
      call(paint);yield frame(f'{i}-race{t}-{mode}-{filt}')
  u.mem_write(enabled,b'\2')
 u.mem_write(m+0x7957,b'\xff');call(paint);call(results);yield frame('results')
 key(68);call(ui);yield frame('menu-after-low')
if __name__=='__main__':
 old=frames('build/VK2-Preview-07/VK2-AGA')
 new=frames(sys.argv[1] if len(sys.argv)>1 else 'build/VK2-AGA')
 for (name,a),(other,b) in zip(old,new,strict=True):
  assert name==other
  if a!=b:
   Path('bench08/fail07.bin').write_bytes(a);Path('bench08/fail08.bin').write_bytes(b)
   raise AssertionError((name,sum(x!=y for x,y in zip(a,b)),next(i for i in range(len(a)) if a[i]!=b[i])))
  print(name,hashlib.sha256(b).hexdigest(),flush=True)
