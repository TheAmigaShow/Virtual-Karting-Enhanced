"""Object projection, source orientation, clipping, keying and target execution."""
from pathlib import Path
import ctypes as C,struct,json,itertools
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];U=C.c_ubyte;I=C.c_int32
lib=C.CDLL(str(R/'build/rtg_scene_host.so'))
u,b=load_hunks(R/'build/rtg_scene.hunk',memory_size=0x1000000)
make,_,_,_,draw=struct.unpack('>5I',u.mem_read(b[0],20))
def call(fn,args):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xf00000)
 u.mem_write(0xf00000,struct.pack('>'+str(len(args)+1)+'I',0xf10000,*args))
 u.emu_start(fn,0xf10000,count=50000000);assert u.reg_read(UC_M68K_REG_PC)==0xf10000
src=bytes(i%9 for i in range(35));lut=bytes((i*7)&255 for i in range(256))
u.mem_write(0x110000,src);u.mem_write(0x111000,lut)
def ceil(a,b):return -(-a//b)
reports=[]
for w,h in [(320,240),(320,256),(854,480)]:
 p=(I*11)();lib.rtg_layout_make(p,w,h);call(make,[0x100000,w,h])
 count=0
 for transparent,transpose,flipx,flipy in itertools.product([0,1],repeat=4):
  for left,low in [(-4,95),(70,40),(165,20)]:
   v=[0]*19;v[2:6]=[0,0,160,100];v[6:10]=[left,low,0,0];v[12:14]=[12,9];v[16:19]=[5,7,3]
   flags=bytes([transparent,transpose,flipx,flipy]);u.mem_write(0x112000,struct.pack('>19i',*v));u.mem_write(0x113000,flags)
   for step in [1,2]:
    out=(U*(p[3]+32))(*([165]*(p[3]+32)))
    lib.rtg_scene_object(p,out,(I*19)(*v),(U*4).from_buffer_copy(flags),(U*35).from_buffer_copy(src),(U*256).from_buffer_copy(lut),step)
    ref=bytearray([165])*(p[3]+32)
    l=w//2+ceil((left-80)*h,120);r=w//2+ceil((left+12-80)*h,120)
    t=h-ceil((low+9)*h,100);bot=h-ceil(low*h,100);dw=r-l;dh=bot-t
    x0=max(l,0);y0=max(t,0);x1=min(r,w);y1=min(bot,h)
    hor,vert=(7,5) if transpose else (5,7)
    if x0<x1 and y0<y1:
     first=(x0-l)*hor*65536//dw;inc=hor*65536//dw
     for y in range(y0,y1,step):
      up=((bot-1-y)*vert*65536//dh)>>16
      for x in range(x0,x1,step):
       across=(first+(x-x0)*inc)>>16
       ix,iy=(up,across) if transpose else (across,up)
       if flipx:ix=4-ix
       if flipy:iy=6-iy
       value=src[iy*5+ix]
       if transparent and value==3:continue
       for yy in range(y,min(y+step,y1)):
        for xx in range(x,min(x+step,x1)):ref[yy*p[2]+xx]=lut[value]
    assert bytes(out)==ref
    u.mem_write(0x300000,bytes([165])*(p[3]+32));call(draw,[0x100000,0x300000,0x112000,0x113000,0x110000,0x111000,step])
    assert bytes(u.mem_read(0x300000,p[3]+32))==ref
    count+=1
 reports.append(dict(width=w,height=h,cases=count,host_reference_exact=True,m68030_reference_exact=True,guard_pitch=True))
(R/'analysis/rtg-object-key3-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('288 object cases: flips/transpose/key/edge clips/wide objects/2x2, host and 68030 PASS')
