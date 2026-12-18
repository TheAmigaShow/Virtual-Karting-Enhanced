from pathlib import Path
import sys,struct
sys.path.insert(0,'../virtualkarting/tools')
from cpu_hunks import load_hunks
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
root=Path('original/VirtualKarting2AGACD/data')
def trace(track,X,Y,a,height=7000,horizon=0,rivals=None,depth_sort=False):
 u,b=load_hunks(root/'VK2')
 m=b[0]
 def put(off,v):u.mem_write(m+off,struct.pack('>I',v&0xffffffff))
 def read(off):return struct.unpack('>I',u.mem_read(m+off,4))[0]
 u.mem_write(b[12],sorted(root.rglob('MP?'))[track].read_bytes())
 for off,c in [(0x7960,255),(0x7956,255),(0x1568,0)]:u.mem_write(m+off,bytes([c]))
 put(0x7532,0x300000)
 u.mem_write(0x300000,b'\xaa'*25600)
 x,y=int((X-256)*1048576),int((512-Y)*1048576)
 u.mem_write(m+0xc1ac,struct.pack('>6i',a<<16,horizon,x,y,height,a))
 if rivals is not None:
  assert len(rivals)==5
  u.mem_write(m+0x7960,b"\0")
  for j,record in enumerate(rivals):
   assert len(record)==64
   u.mem_write(m+0x1479a+64*j,record)
 draws=[];counts=[];depths=[]
 def capture(u,p,size,user):
  if p==m+0x15a4e:
   v=struct.unpack('>20i8B',u.mem_read(m+0x15d18,88))
   depths.append(struct.unpack(">i",u.mem_read(read(0x1179c)-4,4))[0])
   draws.append((v,bytes(u.mem_read(v[1]-1,v[17]*v[18]+2))))
  else:counts.append((hex(p-m),read(0x15994), (read(0x1179c)-m-0x117a0)//16))
 for off in [0x15a4e,0x11700,0x14e18,0x15be4]:u.hook_add(UC_HOOK_CODE,capture,begin=m+off,end=m+off)
 u.reg_write(UC_M68K_REG_SR,0x2000)
 u.reg_write(UC_M68K_REG_A7,0x3f0000)
 u.mem_write(0x3f0000,struct.pack('>I',0x3f1000))
 try:
  u.emu_start(m+0x116ce,0x3f1000,count=2000000)
  assert u.reg_read(UC_M68K_REG_PC)==0x3f1000
 except:
  print(hex(u.reg_read(UC_M68K_REG_PC)-m)); raise
 raw=bytes(u.mem_read(0x300000,25600))
 ref=b''.join(raw[j+48:j+208] for j in range(0,25600,256))
 if depth_sort:draws=[draws[i] for i in sorted(range(len(draws)),key=depths.__getitem__,reverse=True)]
 return draws,counts,ref
if __name__=='__main__':
 d,c,r=trace(1,38,680,0)
 print(c[:12],len(d),r.count(170),[v for v,p in d[:3]])

def composite(draws,s,bg):
 out=bytearray(bg)
 for v,p in draws:
  cx,cy,cw,ch,ax,ay,ox,oy=[i*s for i in v[3:11]]
  w,h=v[13]*s,v[14]*s
  sw,sh,key=v[17:20]
  trans,t,fx,fy=v[20:24]
  if min(w,h)<1:continue
  nx,ny=(h,w) if t else (w,h)
  stepx=min(65535,(65536+nx//2)//nx)*sw
  stepy=min(65535,(65536+ny//2)//ny)*sh
  # The scaler swaps 16.16 halves, then ADDX carries into the next sample.
  # NEG.L seeds X on the first mirrored scanline. Later rows inherit ADD.L.
  skip=max(0,cy-ay-oy if t else cx-ax-ox)
  start=(sw*65536-1-stepx*skip if fx else stepx*skip)
  def swap(v):return ((v&65535)<<16)|((v>>16)&65535)
  inc=swap(-stepx if fx else stepx)
  def samples(carry):
   acc=swap(start)
   indices=[]
   for _ in range(min(nx-skip,ch if t else cw)):
    indices.append(((acc+32768)&65535)-32768)
    acc+=inc+carry
    carry=acc>>32
    acc&=0xffffffff
   return indices
  normal=samples(0)
  first=samples(1) if fx else normal
  for y in range(max(cy,ay+oy),min(cy+ch,ay+oy+h)):
   for x in range(max(cx,ax+ox),min(cx+cw,ax+ox+w)):
    i,j=x-ax-ox,y-ay-oy
    if t:i,j=j,i
    i=(first if j==max(0,cx-ax-ox if t else cy-ay-oy) else normal)[i-skip]
    j=j*stepy>>16
    if fy:j=sh-1-j
    pixel=p[1+j*sw+i] if -1<=j*sw+i<=sw*sh else key
    if not trans or pixel!=key:out[y*160*s+x]=pixel
 return out
