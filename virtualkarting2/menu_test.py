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
 call(setup);call(start);put(ticks,1)
 go(0);assert rd(pal)==0
 put(ticks,110);go(0);assert rd(pal)==1
 go(0);assert rd(pal)==2
 screen('main')
 go(78,78,68);assert rd(phase)==5
 screen('options');go(78,78,77,78,78,78,65);assert rd(phase)==0
 go(78,68);assert rd(phase)==1
 screen('kart');go(79,68);assert rd(kart)==0
 go(78,78,78,68,78,78);assert rd(tr)==3 and rd(pal)==6
 screen('tracks');go(68)
 for cls in (0,1):
  put(kart,cls)
  for i in range(6):
   print(mode,cls,i,flush=True)
   put(tr,i);go(79,68)
   assert rd(phase)==3 and rd(pal)==7 and u.mem_read(q,1)[0]
   call(reset)
   assert rd(m+0x5660)==6
   for _ in range(40):call(step)
   call(paint)
   if i==3:screen('qual')
   assert rd(m+0x5e48)==2999 and u.mem_read(m+0x7960,1)[0]
   # Exercise the original qualifying time and grid selector with a fixture lap.
   put(m+0x7920,1);put(m+0x7930,800);put(m+0x7934,800)
   call(m+0x50b2)
   assert rd(m+0x5660)==1
   go(68);assert u.mem_read(m+0x7957,1)[0]
   call(results)
   if i==3:screen('qualified')
   assert rd(grid+8*(6*(i//3)+3*(1-cls)+i%3))==1
   go(68,68);call(reset)
   assert not u.mem_read(q,1)[0] and rd(m+0xd0b0)==1
   off=2*(i%3)+1-cls
   grp=m+0x1d0000
   assert rd(m+0x1c755c)==rd(grp+0x78+24*off)-rd(grp+0x228+4*off)
   for _ in range(80):call(step)
   call(paint)
   if i==3:screen('race')
   put(m+0x5e48,-181)
   call(step);call(paint);assert rd(m+0x7950)==1
   call(results);assert rd(phase)==4
   if i==3:screen('timeout')
   go(19);call(reset);assert rd(m+0x5e48)==2999
   put(m+0x7920,5);put(m+0x792c,301);put(m+0x7938,5678);put(m+0x7934,876)
   call(step);call(paint);assert rd(m+0x7950)==2
   call(results)
   if i==3:screen('finished')
   go(68);assert rd(phase)==0
 go(78,78,68,76,68);assert u.mem_read(tab+2,1)[0]
for mode in ['AGA','RTG']:check(mode)
