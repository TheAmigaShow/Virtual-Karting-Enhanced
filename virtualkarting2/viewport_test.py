from driving import *
from scenery import *
import hashlib
from unicorn import UC_HOOK_MEM_WRITE
def check(mode,w,h):
 f=Path('build/VK2-'+mode)
 u,b=load_hunks(f,memory_size=0x1800000)
 p=bytes(u.mem_read(b[0],65536)).index(b'V2TK')
 setup,step,paint,m,dst,keysaddr,res,config,reset,handler,tab=struct.unpack('>11I',u.mem_read(b[0]+p+4,44))
 print(mode,hex(m),hex(dst),hex(p))
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000)
  u.reg_write(UC_M68K_REG_A7,0xbf0000)
  u.mem_write(0xbf0000,struct.pack('>I',0xbf1000))
  try:
   u.emu_start(pc,0xbf1000,count=250000000)
   assert u.reg_read(UC_M68K_REG_PC)==0xbf1000
  except:
   print('pc',hex(u.reg_read(UC_M68K_REG_PC)),hex(u.reg_read(UC_M68K_REG_PC)-m));raise
 def key(code):
  u.mem_write(0xb00000,struct.pack('>IBBH',0,1,0,code))
  u.reg_write(UC_M68K_REG_A0,0xb00000);u.reg_write(UC_M68K_REG_A1,tab)
  call(handler)
 def rd(addr):return int.from_bytes(u.mem_read(addr,4),'big')
 def put(addr,val):u.mem_write(addr,struct.pack('>I',val&0xffffffff))
 p=bytes(u.mem_read(b[0],65536)).index(b'V2UI')
 start,ui,phase,main,kart,tr,q,pal,ptr,results,grid,event,ticks,live,option,dirty=struct.unpack('>16I',u.mem_read(b[0]+p+4,64))
 def screen(name):
  Path(f'build/{mode}-{name}-{rd(pal)}.pic').write_bytes(bytes(u.mem_read(dst,64000)))
 def go(*codes):
  for code in codes:
   if code:key(code);key(code+128)
   call(ui)
 from unicorn import UC_HOOK_CODE
 code=bytes(u.mem_read(b[0],65536))
 wh,ht,surf,layout,legacy,op,po,ho,sky,skymap,present,fb,pend=struct.unpack_from('>13I',code,code.index(b'V2HR')+4)
 begin,tick,active,request,finish=struct.unpack_from('>5I',code,code.index(b'V2FL')+4)
 put(wh,w);put(ht,h);put(4,0xe10000)
 guards=[]
 def alloc(uc,pc,size,data):
  n=uc.reg_read(UC_M68K_REG_D0)
  addr=0x1000000+len(guards)*0x300000
  assert n<0x300000
  guards.append(addr+n)
  uc.mem_write(addr+n,b'!'*256)
  uc.reg_write(UC_M68K_REG_D0,addr)
  sp=uc.reg_read(UC_M68K_REG_A7);uc.reg_write(UC_M68K_REG_PC,rd(sp));uc.reg_write(UC_M68K_REG_A7,sp+4)
 u.hook_add(UC_HOOK_CODE,alloc,begin=0xe10000-684,end=0xe10000-684)
 fast=(w,h)==(320,200)
 for routine in ([op] if fast else [op,po,ho]):
  call(routine);assert u.reg_read(UC_M68K_REG_D0)
 if fast:u.mem_write(legacy,b"\xff")
 else:u.mem_write(0xbf0004,struct.pack('>II',layout,sky));call(skymap)
 call(setup);call(start);go(68);call(present)
 def capture(name):
  call(present)
  assert rd(fb)==(dst if fast else rd(surf))
  frame=b''.join(bytes(u.mem_read(rd(fb)+j*rd(layout+8),w)) for j in range(h))
  assert len(set(frame))>25
  for a in guards:assert u.mem_read(a,256)==b'!'*256
  Path(f'build/{w}x{h}-{name}.bin').write_bytes(frame)
  print(w,h,name,len(set(frame)),flush=True)
 capture('menu')
 go(68);call(reset);call(begin)
 for _ in range(200):call(tick)
 call(paint);capture('fly')
 call(finish)
 for _ in range(35):call(step)
 call(paint);capture('game')
 key(2);key(130);call(paint);capture('low')
for w,h in [(320,200),(640,480),(854,480),(320,256),(320,240),(1920,1080),(641,481)]:check('RTG',w,h)
