from display_test08 import pixels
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
   u.emu_start(pc,0xbf1000,count=12000000)
   assert u.reg_read(UC_M68K_REG_PC)==0xbf1000
  except:
   print('pc',hex(u.reg_read(UC_M68K_REG_PC)),hex(u.reg_read(UC_M68K_REG_PC)-m));raise
 def key(code):
  u.mem_write(0xb00000,struct.pack('>IBBH',0,1,0,code))
  u.reg_write(UC_M68K_REG_A0,0xb00000);u.reg_write(UC_M68K_REG_A1,tab)
  call(handler)
 call(setup)
 p=bytes(u.mem_read(b[0],65536)).index(b'V2MP')
 enabled,notice=struct.unpack('>2I',u.mem_read(b[0]+p+4,8))
 key(87);key(215);assert not u.mem_read(enabled,1)[0]
 u.mem_write(notice,bytes(2))
 g=Player()
 prev=(0,0,0,0)
 for t in range(320):
  k=keys(t)
  for a,z,code in zip(prev,k,[76,77,79,78]):
   if a!=z:key(code if z else code+128)
  prev=k
  call(step)
  s=g.step(*k)
  for off in [0xc078,0xc07c,0xc070,0xc1b4,0xc1b8,0xc1c0,0xc1b0,0xd090,0xd04c,0xd05c,0xd070,0xd0b0,0x5e48,0x792c]:
   assert u.mem_read(m+off,4)==g.u.mem_read(g.m+off,4),(t,hex(off),u.mem_read(m+off,4),g.val(off))
  if t in [0,64,155,232,259,312]:
   key(1);key(129);call(paint)
   expected=image(g);out=bytes(u.mem_read(dst,64000))
   assert expected==out,t
   print(t,hashlib.sha256(out).hexdigest()[:12])
   Path(f'build/{mode}-{t}.bin').write_bytes(out)
   key(2);key(130);call(paint)
   assert u.mem_read(res,1)==b'\1'
   cam=g.track,256+s[3]/2**20,512-s[4]/2**20,s[5]
   draws,_,_=trace(*cam,horizon=s[6],rivals=g.opponents(),depth_sort=True)
   buf=composite(draws,1,terrain(cam,1,s[6]))
   bg=b''.join(bytes(v for v in buf[j:j+160] for _ in range(2))*2 for j in reversed(range(0,16000,160))).translate(tracklut)
   low=g.paint(bg)
   displayed=pixels(u,b[0],call,mode,dst,2)
   assert displayed==low,(t,sum(a!=b for a,b in zip(low,displayed)))
   Path(f'build/{mode}-{t}-low.bin').write_bytes(displayed)
 for j in range(3100):
  call(step)
  if j%100==0:call(paint)
 print('timer',int.from_bytes(u.mem_read(m+0x5e48,4),'big',signed=True),'ended',u.mem_read(m+0x7957,1))
 key(69);assert u.mem_read(tab+2,1)==b'\xff'
 call(reset);assert u.mem_read(m+0xc078,8)==Player().u.mem_read(0x1c078,8)
for mode in ['AGA','RTG']:check(mode)
