from driving import *
from scenery import *
import hashlib
from unicorn import UC_HOOK_MEM_WRITE
def check(mode):
 f=Path('build/VK2-'+mode)
 u,b=load_hunks(f,memory_size=0xc00000)
 p=bytes(u.mem_read(b[0],65536)).index(b'V2TK')
 setup,step,paint,m,dst,keysaddr,res,config,reset,handler,tab=struct.unpack('>11I',u.mem_read(b[0]+p+4,44))
 print(mode,hex(m),hex(dst),hex(p))
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000)
  u.reg_write(UC_M68K_REG_A7,0xbf0000)
  u.mem_write(0xbf0000,struct.pack('>I',0xbf1000))
  try:
   u.emu_start(pc,0xbf1000,count=100000000)
   assert u.reg_read(UC_M68K_REG_PC)==0xbf1000
  except:
   print('pc',hex(u.reg_read(UC_M68K_REG_PC)),hex(u.reg_read(UC_M68K_REG_PC)-m));raise
 def key(code):
  u.mem_write(0xb00000,struct.pack('>IBBH',0,1,0,code))
  u.reg_write(UC_M68K_REG_A0,0xb00000);u.reg_write(UC_M68K_REG_A1,tab)
  call(handler)
 call(setup)
 p=bytes(u.mem_read(b[0],65536)).index(b'V2MP')
 enabled,notice,bufaddr=struct.unpack('>3I',u.mem_read(b[0]+p+4,12))
 assert u.mem_read(enabled,1)[0]==2
 assert u.mem_read(bufaddr,174080)==Path('build/track1.mips').read_bytes()
 p=bytes(u.mem_read(b[0],65536)).index(b'V2TR')
 req,cur,pending,select,cache=struct.unpack('>5I',u.mem_read(b[0]+p+4,20))
 p=bytes(u.mem_read(b[0],65536)).index(b'V2FL')
 begin,tick,active,pending,finish=struct.unpack('>5I',u.mem_read(b[0]+p+4,20))
 def read(a):return int.from_bytes(u.mem_read(a,4),'big',signed=True)
 for i,f in enumerate(sorted(root.rglob('FS?'))):
  key(80+i);key(208+i);call(reset);call(step);call(paint)
  first=u.mem_read(dst,64000)
  call(reset);call(begin)
  n=f.stat().st_size
  print(mode,i,n,flush=True)
  for t in range(n):
   call(tick)
   assert read(m+0x6af4)==t+1
   assert read(m+0x5e48)==2999
   if t in [0,100,200,400,800,1000,n-1]:
    call(paint)
    print(t,read(m+0xc1bc),read(config+40))
    Path(f'build/{mode}-flight{i}-{t}.bin').write_bytes(bytes(u.mem_read(dst,64000)))
    key(2);key(130);call(paint);key(1);key(129)
  call(tick);call(paint)
  assert not u.mem_read(active,1)[0] and u.mem_read(dst,64000)==first
  call(reset);call(begin);call(tick);call(finish);call(paint)
  assert u.mem_read(dst,64000)==first
for mode in ['AGA','RTG']:check(mode)
