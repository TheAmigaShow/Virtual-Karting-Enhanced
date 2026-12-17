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
 from unicorn import UC_HOOK_CODE
 code=bytes(u.mem_read(b[0],65536))
 init,load,save,best,status,gen,slot,buf,sound=struct.unpack_from('>9I',code,code.index(b'V2SV')+4)
 mip=struct.unpack_from('>I',code,code.index(b'V2MP')+4)[0]
 files={}
 dos=0xa50000
 def stub(uc,pc,size,_):
  off=pc-dos
  d1,d2,d3=[u.reg_read(k) for k in (UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3)]
  if off==-30:
   name=bytes(u.mem_read(d1,40)).split(b'\0')[0]
   assert name.startswith(b'PROGDIR:VK2-Profile.')
   n=1+int(name[-1:])
   value=n if d2==1006 or n in files else 0
  elif off==-36:value=1
  elif off==-42:
   raw=files[d1][:d3];u.mem_write(d2,raw);value=len(raw)
  elif off==-48:files[d1]=bytes(u.mem_read(d2,d3));value=d3
  else:raise AssertionError(off)
  u.reg_write(UC_M68K_REG_D0,value)
  sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
 u.hook_add(UC_HOOK_CODE,stub,begin=dos-1000,end=dos)
 def io(fn):u.reg_write(UC_M68K_REG_A6,dos);call(fn)
 call(setup);io(init);io(load);io(save);assert not files
 key(85);key(213);call(ui);put(kart,0);call(reset)
 put(m+0x7934,1849);call(step);assert rd(best+40)==1849
 key(2);key(130);key(87);key(215);key(33);key(161)
 io(save);assert rd(gen)==1 and len(files[1])==88
 put(m+0x7934,1600);call(step);io(save);assert rd(gen)==2
 for broken in [None,b'short',files[2]+b'x',files[2][:36]+b'X'+files[2][37:]]:
  if broken:files[2]=broken
  io(init);put(tr,0);put(kart,1);u.mem_write(res,b'\0');u.mem_write(mip,b'\2');u.mem_write(sound,b'\5');io(load)
  assert (rd(tr),rd(kart),u.mem_read(res,1)[0],u.mem_read(mip,1)[0],u.mem_read(sound,1)[0])==(5,0,1,0,6)
  assert rd(best+40)==(1849 if broken else 1600)
  assert all(rd(best+4*j)==999999 for j in range(12) if j!=10)
 print('profile recovery and record slot OK')
for mode in ['AGA','RTG']:check(mode)
