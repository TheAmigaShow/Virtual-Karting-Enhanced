from display_test08 import pixels
from driving import *
from scenery import *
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
 call(setup)
 p=bytes(u.mem_read(b[0],65536)).index(b'V2TR')
 req,cur=struct.unpack('>2I',u.mem_read(b[0]+p+4,8))
 u.mem_write(req,b'\0');call(reset);u.mem_write(keysaddr,b'\xff\0\0\0')
 g=Player(0)
 for t in range(57):
  call(step);s=g.step(1,0,0,0)
 cam=0,256+s[3]/2**20,512-s[4]/2**20,s[5]
 def draw(sort):
  return trace(*cam,horizon=s[6],rivals=g.opponents(),depth_sort=sort)[0]
 original,ordered=draw(False),draw(True)
 for k in (1,2):
  u.mem_write(res,bytes([k-1]))
  call(paint)
  count,order=struct.unpack('>II',u.mem_read(config+40,8))
  entries=list(struct.iter_unpack('>Ii',u.mem_read(order,count*8)))
  assert count==len(original)
  assert entries==sorted(sorted(entries),key=lambda e:-e[1])
  terrain_pixels=terrain(cam,3-k,s[6],filter_mode=2)
  def expected(parts):
   buf=composite(parts,3-k,terrain_pixels)
   if k==1:bg=b''.join(buf[j:j+320] for j in reversed(range(0,64000,320)))
   else:bg=b''.join(bytes(v for v in buf[j:j+160] for _ in range(2))*2 for j in reversed(range(0,16000,160)))
   return g.paint(bg.translate(tracklut))
  out=pixels(u,b[0],call,mode,dst,k)
  assert out==expected(ordered)
  changes=[i for i,(a,b) in enumerate(zip(out,expected(original))) if a!=b]
  print(mode,k,len(changes),[(i%320,i//320) for i in changes[:6]])
  if k==2:assert 2*(99-38)*320+220 in changes
for mode in ('AGA','RTG'):check(mode)
