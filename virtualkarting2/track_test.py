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
 key(76)
 for i in [0,1,2,3,4,5,1]:
  print(mode,i,flush=True)
  key(80+i);key(208+i)
  assert u.mem_read(req,1)==bytes([i]) and u.mem_read(pending,1)[0]
  call(reset)
  assert u.mem_read(m+0x7a000,615828)==Path(f'track{i}.decoded.bin').read_bytes()
  assert u.mem_read(m+0x15c000,4096)==sorted(root.rglob('MP?'))[i].read_bytes()
  g=Player(i)
  for t in range(48):
   call(step)
   s=g.step(1,0,0,0)
   for off in [0xc078,0xc07c,0xc070,0xc1b4,0xc1b8,0xc1c0,0xc1b0,0xd090,0xd04c,0xd05c,0xd070,0xd0b0,0x5e48,0x792c]:
    assert u.mem_read(m+off,4)==g.u.mem_read(g.m+off,4),(t,hex(off),u.mem_read(m+off,4),g.val(off))
   if t==47:
    assert u.mem_read(bufaddr,174080)==Path(f'build/track{i}.mips').read_bytes()
    cam=g.track,256+s[3]/2**20,512-s[4]/2**20,s[5]
    draws,_,_=trace(*cam,horizon=s[6],rivals=g.opponents(),depth_sort=True)
    for k in (1,2):
     key(k);key(k+128)
     frames=[]
     for state,button in [(0,87),(1,36),(2,87)]:
      key(button);key(button);key(button+128)
      assert u.mem_read(enabled,1)[0]==state
      call(paint)
      assert u.mem_read(notice,2)==bytes([0,99])
      label=Path('../virtualkarting/work/filter-extra/notice-'+['off','on','extra'][state]+'.bin').read_bytes()
      displayed=pixels(u,b[0],call,mode,dst,k)
      assert b''.join(displayed[320*j+96:320*j+224] for j in range(187,196))==label
      u.mem_write(notice,bytes(2));call(paint)
      out=pixels(u,b[0],call,mode,dst,k)
      buf=composite(draws,3-k,terrain(cam,3-k,s[6],filter_mode=state))
      if k==1:bg=b''.join(buf[j:j+320] for j in reversed(range(0,64000,320)))
      else:bg=b''.join(bytes(v for v in buf[j:j+160] for _ in range(2))*2 for j in reversed(range(0,16000,160)))
      expected=g.paint(bg.translate(tracklut))
      assert expected==out,(i,k,state,sum(a!=b for a,b in zip(expected,out)))
      frames.append(out)
      Path(f'build/{mode}-track{i}-{k}-{state}.raw').write_bytes(out)
     assert len(set(frames))==3
     print(k,sum(a!=b for a,b in zip(frames[0],frames[2])))
  key(19);key(147);assert u.mem_read(pending,1)[0]
  call(reset);call(step);g=Player(i);g.step(1,0,0,0)
  assert u.mem_read(m+0xc078,8)==g.u.mem_read(g.m+0xc078,8)
  call(paint)
for mode in ['AGA','RTG']:check(mode)
