"""Exercise both sampling modes, full-resolution baseline parity and switching."""
import struct,json,hashlib
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
class Game:
 def __init__(self,name):
  self.u,b=load_hunks(R/'build'/name,memory_size=0x1000000);u=self.u
  u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
  code=bytes(u.mem_read(b[0],65536))
  def tag(t,n):return struct.unpack_from('>'+str(n)+'I',code,code.index(t)+4)
  self.setup,self.render,self.keys,self.dst,_,_,self.due=tag(b'VKAP',7)
  self.reset,self.main,_,_=tag(b'VKFR',4)
  self.phase,self.track,self.cls,self.event,self.load,self.prepare,_=tag(b'VKSE',7)
  self.fly,*_=tag(b'VKFO',7)
  self.keyhandler=tag(b'VKJY',20)[17]
  self.c2p=tag(b'VKCP',1)[0] if b'VKCP' in code else None
  self.res=tag(b'VKLO',5) if b'VKLO' in code else None
  self.call(self.setup)
 def put(self,a,v):self.u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def call(self,pc):
  u=self.u;u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);self.put(0xef0000,0xef1000)
  u.emu_start(pc,0xef1000,count=12000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
 def scene(self,t,c,view):
  self.put(self.track,t);self.put(self.cls,c);self.call(self.load);self.call(self.reset)
  self.put(self.phase,3);self.u.mem_write(self.fly,b'\0')
  self.u.mem_write(self.main+0xc7dc,bytes([255 if view==0 else 0]));self.put(self.due,0)
 def pixels(self):return bytes(self.u.mem_read(self.dst,64000))
reports=[]
for mode in ['AGA','RTG']:
 g=Game('VK-Performance-'+mode);baseline=Game('VK-Controls-'+mode)
 # Real RAWKEY events select the mode without leaking into menu actions.
 for key,want in [(2,1),(0x82,1),(1,0),(0x81,0)]:
  g.u.mem_write(0xed0000,bytes(24));g.u.mem_write(0xed0004,b'\1')
  g.u.mem_write(0xed0006,struct.pack('>H',key));g.u.reg_write(UC_M68K_REG_A0,0xed0000)
  g.call(g.keyhandler);assert g.u.mem_read(g.res[0],1)==bytes([want])
 cases=[]
 for t,c,view in [(t,c,v) for t in range(3) for c in range(2) for v in range(2)]:
  for x in [g,baseline]:x.scene(t,c,view)
  g.u.mem_write(g.res[0],b'\0');g.call(g.render);baseline.call(baseline.render)
  assert g.pixels()==baseline.pixels(),(mode,t,c,view,'1x1 baseline')
  full=g.pixels();g.u.mem_write(g.res[0],b'\1');g.call(g.render)
  low=g.pixels();assert low!=full
  # Compact scene is expanded before overlays. Verify expansion independently.
  small=bytes(g.u.mem_read(g.res[2],16000));dest=0xe00000
  g.u.reg_write(UC_M68K_REG_A0,g.res[2]);g.u.reg_write(UC_M68K_REG_A1,dest);g.call(g.res[4])
  expected=b''.join(b''.join(bytes([p,p]) for p in small[y*160:(y+1)*160])*2 for y in range(100))
  assert bytes(g.u.mem_read(dest,64000))==expected
  g.u.mem_write(g.res[0],b'\0');g.call(g.render);assert g.pixels()==full,(mode,t,c,view,'switchback')
  cases.append(dict(track=t,cc=125 if c else 100,view=view,low_sha256=hashlib.sha256(low).hexdigest()))
  print(mode,t,c,view,'PASS',flush=True)
 if g.c2p:
  g.u.mem_write(g.res[1],b'\1');g.u.mem_write(g.fly,b'\xff')
  g.u.reg_write(UC_M68K_REG_A1,0xd00000);g.call(g.c2p)
  planar=bytes(g.u.mem_read(0xd00000,64000))
  decoded=bytes(sum(((planar[b*8000+y*40+x//8]>>(7-x%8))&1)<<b for b in range(8)) for y in range(200) for x in range(320))
  assert decoded==expected,'Kalms 2x2 conversion'
  g.u.mem_write(g.fly,b'\0')
 # Instruction counts isolate render cost at a fixed state, not hardware timing.
 counts={}
 for view in [0,1]:
  g.scene(1,1,view);pair=[]
  for res in [0,1]:
   g.u.mem_write(g.res[0],bytes([res]));n=[0]
   h=g.u.hook_add(UC_HOOK_CODE,lambda *args:n.__setitem__(0,n[0]+1))
   g.u.ctl_remove_cache(0,0x1000000);g.call(g.render);g.u.hook_del(h);pair.append(n[0])
  counts['3D' if view==0 else '2D']=pair
 reports.append(dict(backend=mode,binary_sha256=hashlib.sha256((R/'build'/('VK-Performance-'+mode)).read_bytes()).hexdigest(),cases=cases,render_instruction_counts=counts,scope='CPU checks; instruction counts are not 68030 frame timings'))
assert reports[0]['cases']==reports[1]['cases']
(R/'analysis/performance-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print([r['render_instruction_counts'] for r in reports])
