"""VK2 original 68030 routines in a headless test harness."""
from overlays import Overlay
from scenery import *
class Player(Overlay):
 def put(self,k,n):self.u.mem_write(self.m+k,struct.pack('>I',n&0xffffffff))
 def val(self,k):return int.from_bytes(self.u.mem_read(self.m+k,4),'big',signed=True)
 def flag(self,k,v):self.u.mem_write(self.m+k,bytes([255 if v else 0]))
 def __init__(self,track=1,fast=True):
  super().__init__()
  self.track=track
  u,m=self.u,self.m
  u.mem_map(0xdff000,4096)
  u.mem_write(self.b[20],sorted(root.rglob('GRP'))[track//3].read_bytes())
  data=Path(f'track{track}.decoded.bin').read_bytes()
  u.mem_write(self.b[7]+0x5000,data)
  u.mem_write(m+0x10167,data[-1:])
  self.call(m+0x7338,m+0x7356)
  self.put(0x7948,track%3)
  self.put(0x2568,1)
  self.put(0x4604+4*(track%3),7000)
  self.flag(0x795f,fast)
  self.flag(0x7959,True)
  self.flag(0x104c4,True)
  self.flag(0x5e4c,True)
  self.call(m+0xb43c)
  self.put(0xc1bc,7000)
  self.put(0xc1c0,(self.val(0xc070)>>16)&1023)
  self.put(0xd0b0,6)
  self.put(0x5e48,2999)
  self.put(0x7920,0)
  self.put(0x792c,0)
  self.started=True
  self.flag(0x7955,True)
  self.put(0x7934,999999)
  self.put(0x793c,0)
  self.put(0xf414,0)
  bank=sorted(root.rglob('O?'+('H' if fast else 'L')))[track].read_bytes()
  offsets=struct.unpack_from('>5I',bank)
  u.mem_write(self.b[8],struct.pack('>5I',*(self.b[8]+40+o for o in offsets))+bank[20:])
  self.call(m+0x66ae,m+0x6746)
 def opponents(self):
  return [bytes(self.u.mem_read(self.m+0x1479a+64*j,64)) for j in range(5)]
 def step(self,gas,brake,left,right,drivers=True):
  m=self.m
  self.flag(0x7960,drivers is None)
  if drivers is True:self.call(self.b[17]+0x112)
  elif drivers:self.u.mem_write(m+0x1479a,b''.join(drivers))
  self.call(m+0xc67a,m+0xcabe)
  self.controls(gas,brake,left,right)
  self.call(m+0xcae2,m+0xce3c)
  self.call(m+0xc0a8)
  return self.state()
 def state(self):
  return tuple(self.val(k) for k in (0xc078,0xc07c,0xc070,0xc1b4,0xc1b8,0xc1c0,0xc1b0,0xd090,0xd04c,0xd05c,0xd070,0xd0b0,0x5e48,0x792c))
if __name__=='__main__':
 g=Player()
 print(g.state())
 for t in range(170):
  try:s=g.step(t<100,t>=100,False,70<t<85)
  except:print(hex(g.u.reg_read(UC_M68K_REG_PC)-g.m));raise
  if t%15==0:print(t,round(s[0]/2**20+256),round(512-s[1]/2**20),s[5:])
