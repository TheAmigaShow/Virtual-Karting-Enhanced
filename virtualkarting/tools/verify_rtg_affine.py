"""Reference and compiled 68030 tests of flyover, cropping and wider coverage."""
from pathlib import Path
import ctypes as C,struct,json,subprocess
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];U=C.c_ubyte;I=C.c_int32
subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-shared','-fPIC','prototype/rtg_layout.c','-o','build/rtg_affine_host.so'],cwd=R,check=True)
lib=C.CDLL(str(R/'build/rtg_affine_host.so'));u,b=load_hunks(R/'build/rtg_affine.hunk',memory_size=0x1000000)
make,draw=struct.unpack('>2I',u.mem_read(b[0],8))
def call(fn,args):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xf00000)
 u.mem_write(0xf00000,struct.pack('>'+str(len(args)+1)+'I',0xf10000,*args));u.emu_start(fn,0xf10000,count=150000000)
 assert u.reg_read(UC_M68K_REG_PC)==0xf10000
tex=(R/'build/race-texture.bin').read_bytes();lut=bytes((i*37+11)%256 for i in range(256));u.mem_write(0x200000,tex);u.mem_write(0x100100,lut)
def div(a,b):return abs(a)//abs(b)*(-1 if (a<0)!=(b<0) else 1)
def signed(a):return (a+2**31)%2**32-2**31
def ceil(a,b):return -(-a//b)
reports=[];frames={}
for w,h in [(320,240),(320,256),(640,480),(854,480),(641,481)]:
 p=(I*11)();lib.rtg_layout_make(p,w,h);call(make,[0x100000,w,h])
 for clip in [(0,0,160,100),(25,20,100,60),(-20,-5,90,70),(0,0,0,0)]:
  v=[0x12345678,-0x12345000,0x17003,-0x3f01,0x4701,0x1a345,0,0,0,*clip]
  u.mem_write(0x101000,struct.pack('>13i',*v))
  for step in [1,2]:
   out=(U*(p[3]+32))(*([165]*(p[3]+32)))
   lib.rtg_scene_affine(p,out,(I*13)(*v),(U*len(tex)).from_buffer_copy(tex),(U*256).from_buffer_copy(lut),step)
   l=w//2+ceil((clip[0]-80)*h,120);r=w//2+ceil((clip[0]+clip[2]-80)*h,120)
   if clip[0]==0 and clip[2]==160:l,r=0,w
   t=ceil(clip[1]*h,100);bot=ceil((clip[1]+clip[3])*h,100)
   ref=bytearray([165])*(p[3]+32)
   for y in range(h):ref[y*p[2]:y*p[2]+w]=bytes([lut[0]])*w
   xi=div(v[2]*120,h);yi=div(v[3]*120,h)
   if clip[2]>0 and clip[3]>0:
    for y in range(max(0,t),min(h,bot),step):
     rx=signed(v[0]+div(v[4]*(y*100-clip[1]*h),h));ry=(v[1]+div(v[5]*(y*100-clip[1]*h),h))&0xffffffff
     for x in range(max(0,l),min(w,r),step):
      cx=signed(v[2]*(81-clip[0])+(x-w//2)*xi);cy=(v[3]*(81-clip[0])+(x-w//2)*yi)&0xffffffff
      val=lut[tex[((rx>>16)+(ry&0x7fe00)+(cx>>16)+(cy&0xfffffe00))&0x7ffff]]
      for yy in range(y,min(y+step,h,bot)):
       for xx in range(x,min(x+step,w,r)):ref[yy*p[2]+xx]=val
   assert bytes(out)==ref
   u.mem_write(0x300000,bytes([165])*(p[3]+32));call(draw,[0x100000,0x300000,0x101000,0x200000,0x100100,step])
   assert bytes(u.mem_read(0x300000,p[3]+32))==ref
   if clip==(0,0,160,100) and step==1:frames[w]=bytes(out)
 reports.append(dict(width=w,height=h,clip_and_step_cases=8,host_and_m68030_exact=True,guards=True))
for y in range(480):assert frames[854][y*864+107:y*864+747]==frames[640][y*640:(y+1)*640]
(R/'analysis/rtg-affine-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('40 flyover cases: native 68030, clips, borders, odd 2x2 edges and wide central crop PASS')
