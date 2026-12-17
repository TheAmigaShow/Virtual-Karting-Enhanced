from scenery import *
from race_frame_bridge import RaceFrameBridge
build=Path('../virtualkarting/build')
palette=(build/'integration-palette.rgb').read_bytes()
tracklut=(build/'race-track-lut.bin').read_bytes()
hudlut=(build/'integration-hud-lut.bin').read_bytes()
kartlut=(build/'integration-cockpit-lut.bin').read_bytes()
DST,HEAD,DESC,HL,CL,EMPTY=0x300000,0x320000,0x321000,0x322000,0x323000,0x324000
class Overlay:
 def __init__(self):
  self.u,self.b=load_hunks(root/'VK2')
  self.m=self.b[0]
  self.cop=self.b[25]
  self.u.mem_write(HL,hudlut)
  self.u.mem_write(CL,kartlut)
  def module(name,addr):
   v,base=load_hunks(build/(name+'_composite.hunk'),start=addr)
   self.u.mem_write(addr,bytes(v.mem_read(addr,4096)))
   return self.read(addr)
  self.hud=module('hud',0x330000)
  self.kart=module('cockpit',0x332000)
 def read(self,p):return int.from_bytes(self.u.mem_read(p,4),'big')
 def word(self,p):return int.from_bytes(self.u.mem_read(p,2),'big')
 def call(self,pc,end=0x3f1000,args=()):
  u=self.u
  u.reg_write(UC_M68K_REG_SR,0x2000)
  u.reg_write(UC_M68K_REG_A7,0x3f0000)
  u.mem_write(0x3f0000,struct.pack('>I',0x3f1000))
  for reg,v in zip((UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2),args):u.reg_write(reg,v)
  u.emu_start(pc,end,count=3000000)
  assert u.reg_read(UC_M68K_REG_PC)==end
 def controls(self,gas,brake,left,right):
  u,m=self.u,self.m
  if not hasattr(self,'started'):
   for off,v in [(0xd038,0),(0xd040,0),(0xd03c,256),(0xd044,3000),(0xd070,0),(0xd080,16),(0xd078,-256),(0xd07c,256)]:
    u.mem_write(m+off,struct.pack('>i',v))
   self.started=True
  u.mem_write(self.b[21]+0x70b,bytes([gas,brake,left,right]))
  u.mem_write(self.b[21]+0x78c,b'\0')
  self.call(m+0xf48c)
  return (self.read(m+0xd038),self.read(m+0xd040),int.from_bytes(u.mem_read(m+0xd070,4),'big',signed=True))
 def compose(self,bg,pose,speed,gear,rpm,ticks,position=6,height=7000,horizon=0,visible=True,verify=True):
  u,m,c=self.u,self.m,self.cop
  assert len(bg)==64000 and 1<=gear<=6 and 1<=position<=6 and 0<=ticks<3000
  live=pose is None
  if live:pose=0
  for off,on in [(0x7955,visible),(0x104c4,True),(0xf418,pose>=3),(0x5e4c,True),(0xd0c4,False),(0xd0c3,False)]:
   if live and off==0xf418:continue
   u.mem_write(m+off,bytes([255 if on else 0]))
  for off,v in [(0xd724,0),(0xd040,[0,0,0,1500,2500][pose]),(0xd038,[0,150,250,0,0][pose]),(0xc1bc,height),(0xc1b0,horizon),(0x7920,0),(0x5e48,ticks),(0xd0b0,position),(0xd04c,rpm),(0xd05c,gear),(0xd090,speed*73),(0x792c,2999-ticks)]:
   if live and off in (0xd038,0xd040):continue
   u.mem_write(m+off,struct.pack('>i',v))
  u.mem_write(self.b[22]+0xc30,bytes(32))
  self.call(m+0xc972,m+0xcabe)
  return self.paint(bg,pose if not live else None,visible,verify)
 def paint(self,bg,pose=None,visible=True,verify=True):
  u,m,c=self.u,self.m,self.cop
  live=pose is None
  self.call(m+0xceb6)
  self.call(m+0x111c8)
  self.pose=self.read(m+0x116c4)
  if visible and not live:assert self.pose==pose
  def ptr(p):return self.word(p+2)*65536+self.word(p+6)
  heads=[ptr(c+0x44+i*8) or EMPTY for i in range(8)]
  u.mem_write(HEAD,struct.pack('>8I',*heads))
  guard=b'\x5a'*256
  u.mem_write(DST-256,guard+bg+guard)
  self.call(self.hud,args=(HEAD,DST,HL))
  expected=bytearray(bg)
  def rect(pos,ctl):
   y=(pos>>8)|((ctl&4)<<6)
   return 2*(pos&255)+(ctl&1)-128,y-65,((ctl>>8)|((ctl&2)<<7))-y
  self.segments=[]
  for ch in reversed(range(8)):
   p=heads[ch]
   for _ in range(64):
    ctl=self.word(p+8)
    x,y,n=rect(self.word(p),ctl)
    if n<=0:break
    assert not ctl&128
    self.segments.append((ch,x,y,n))
    if verify:RaceFrameBridge.draw(self,expected,p+16,0,x,y,n,hudlut[ch*16:][:16])
    p+=(n+1)*16
  if verify:assert u.mem_read(DST,64000)==expected
  self.pairs=[]
  for i in range(3):
   x,y,n=rect(self.word(c+0x11be+8*i),self.word(c+0x11d6+8*i))
   if n<=0 or y==-65:continue
   p=c+0x1224+i*16
   a,b=ptr(p),ptr(p+8)
   # The Copper stops at the screen bottom even when the pose runs out sooner.
   n=min(n,(b-a)//16)
   assert self.b[5]<=a<b and b+n*16<=self.b[5]+38080,(height,horizon,pose,i,x,y,n,hex(a),hex(b))
   self.pairs.append((x,y,n))
   u.mem_write(DESC,struct.pack('>IIiii',a,b,x,y,n))
   self.call(self.kart,args=(DESC,DST,CL))
   if verify:RaceFrameBridge.draw(self,expected,a,b,x,y,n,kartlut)
  assert bytes(u.mem_read(DST-256,256))==guard==bytes(u.mem_read(DST+64000,256))
  result=bytes(u.mem_read(DST,64000))
  if verify:assert result==expected
  return result
if __name__=='__main__':
 ov=Overlay()
 buf=ov.compose(Path('pack.raw').read_bytes()[:64000].translate(tracklut),0,126,4,9600,2530)
 print(ov.segments,ov.pairs)
 Path('overlay.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(palette[i*3:i*3+3] for i in buf))
