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
 from unicorn import UC_HOOK_CODE
 code=bytes(u.mem_read(b[0],65536))
 w,h=struct.unpack_from('>II',code,code.index(b'V2HR')+4)
 # Locate the request call immediately after graphics.library opens.
 site=code.index(bytes.fromhex('70284eaefdd8'))
 gfxptr=rd(b[0]+site+8)
 pos=code.index(bytes.fromhex('6100'),site)
 entry=b[0]+pos+2+struct.unpack_from('>h',code,pos+2)[0]
 ex,asl,gfx,r=0x980000,0x990000,0x9a0000,0x9b0000
 put(4,ex);put(gfxptr,gfx)
 p96,cgx=0x9c0000,0x9d0000
 def stub(uc,pc,size,data):
  a0,a1,d1=[uc.reg_read(k) for k in (UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_D1)]
  ret=1
  if pc==ex-552:
   name=bytes(u.mem_read(a1,32)).split(b'\0')[0]
   ret={b'asl.library':asl,b'Picasso96API.library':p96 if has_p96 else 0,b'cybergraphics.library':cgx if has_cgx else 0}[name]
  elif pc==p96-84:
   assert has_p96 and d1==6 and uc.reg_read(UC_M68K_REG_D0)==mid
   ret=int(driver=='p96')
  elif pc==cgx-54:
   assert has_cgx and uc.reg_read(UC_M68K_REG_D0)==mid
   ret=int(driver=='cgx')
  elif pc==asl-48:ret=r
  elif pc==asl-60:put(r,mid);ret=int(not cancel)
  elif pc==gfx-756:
   u.mem_write(a1,bytes(128))
   assert uc.reg_read(UC_M68K_REG_D2)==mid
   if d1==0x80000000:
    put(a1+18,flags)
   if d1==0x80001000:
    u.mem_write(a1+16,struct.pack('>H',depth));u.mem_write(a1+30,struct.pack('>HH',x-1,y-1))
   ret=128
  elif pc==asl-54:assert a0==r
  elif pc==ex-414:closed.append(a1)
  else:raise AssertionError(hex(pc))
  calls.append(pc);uc.reg_write(UC_M68K_REG_D0,ret)
  sp=uc.reg_read(UC_M68K_REG_A7);uc.reg_write(UC_M68K_REG_PC,rd(sp));uc.reg_write(UC_M68K_REG_A7,sp+4)
 u.hook_add(UC_HOOK_CODE,stub,begin=ex-1024,end=cgx)
 mid,flags,has_p96,has_cgx,driver=0x50001234,0,False,False,None
 closed=[]
 for x,y,depth,cancel,valid in [(320,200,8,0,1),(640,480,8,0,1),(1920,1080,8,0,1),(640,480,8,1,0),(640,480,16,0,0),(2560,1440,8,0,0),(256,200,8,0,0)]:
  calls=[];call(entry)
  assert calls[-2:]==[asl-54,ex-414]
  assert u.reg_read(UC_M68K_REG_D0)==(0x50001234 if valid else 0xffffffff)
  if valid:assert (rd(w),rd(h))==(x,y)
 x,y,depth,cancel=800,600,8,False
 for mid,flags,has_p96,has_cgx,driver,valid in [
   (0x10001100,0,0,0,None,1),(0x44001100,1<<31,0,0,None,1),
   (0x43001100,0,1,0,'p96',1),(0x44001100,0,0,1,'cgx',1),
   (0x44001100,0,1,1,'cgx',1),(0x44001100,0,1,1,'p96',1),
   (0x8000,0,1,1,None,0),(0x8000,0,0,0,None,0)]:
  closed=[]; calls=[]; call(entry)
  assert closed==[asl]+[p96]*has_p96+[cgx]*has_cgx
  assert u.reg_read(UC_M68K_REG_D0)==(mid if valid else 0xffffffff)
  if valid:assert (rd(w),rd(h))==(x,y)
 print('ASL, P96 and CGX driver stub checks passed')
check('RTG')
