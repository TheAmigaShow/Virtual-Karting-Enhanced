"""Independent footprint/compact-texture oracle for variable-resolution ground."""
from pathlib import Path
import ctypes as C,struct,subprocess,json
R=Path(__file__).resolve().parents[1];W=R/'work/filter-extra';P=W/'prototype'
(W/'host.c').write_text('#define rtg_scene_background rtg_scene_background_original\n#include "prototype/rtg_layout.c"\n#undef rtg_scene_background\n#define MIP_HOST 1\n#include "prototype/mipmap_edges.c"\nu8 mip_enabled=2; const u8 *mip_texture; u32 mip_native_allowed=1;\nvoid rtg_scene_background(const struct rtg_layout*p,u8*out,const s32*cam,const s32*trig,const u8*tex,const u8*lut,const u8*sky,u32 rows,const s32*map,u32 mode,u32 step) {\n rtg_scene_background_original(p,out,cam,trig,tex,lut,sky,rows,map,mode,step);\n if(mip_enabled && mip_native_allowed)mip_edge_filter(p,out,cam,trig,tex,lut,sky,rows,map,mode,step);\n}\n')
subprocess.run(['cc','-O2','-shared','-fPIC',str(W/'host.c'),'-o',str(W/'host.so')],cwd=R,check=True)
lib=C.CDLL(str(W/'host.so'));U=C.c_ubyte;I=C.c_int32
texture=(R/'build/session-track-0.bin').read_bytes()[0x5000:0x85000];lut=(R/'build/race-track-lut.bin').read_bytes();mips=(R/'work/filter-extra/track-0.mips').read_bytes()
ct=(U*len(texture)).from_buffer_copy(texture);cl=(U*256).from_buffer_copy(lut);cm=(U*len(mips)).from_buffer_copy(mips);C.c_void_p.in_dll(lib,'mip_texture').value=C.addressof(cm)
trig=struct.unpack('>4096i',(R/'build/race-trig.bin').read_bytes()[:16384]);cg=(I*4096)(*trig)
def signed(n):return (n+2**31)%2**32-2**31
def div(a,b):return abs(a)//abs(b)*(-1 if (a<0)!=(b<0) else 1)
reports=[]
for w,h in [(320,240),(320,256),(640,480),(854,480),(641,481),(1280,720),(1920,1080),(321,241)]:
 for horizon in [0,12,-20]:
  p=(I*11)();assert lib.rtg_layout_make(p,w,h);cam=[horizon,145336381,493222162,14000,277];cc=(I*5)(*cam);map_=(I*w)()
  for step in [1,2]:
   output=(U*(p[3]+32))(*([165]*(p[3]+32)));lib.rtg_scene_background(p,output,cc,cg,ct,cl,None,0,map_,1,step)
   expected=bytearray([165])*(p[3]+32);levels=[]
   for y in range(0,h,step):
    den=(101-2*horizon)*h-200*y
    if den>=0:
     skyrow=119+horizon-(199-y*200//h)//2;v=lut[6 if skyrow-20<49 else 7 if skyrow-20==49 else 14];row=bytes([v])*w;lev=0
    else:
     q=div(cam[3]*2*h,den);xs=signed(trig[1024+277]*q)>>4;ys=signed(trig[277]*q)>>11
     sx=div(xs*120,h);sy=div(ys*120,h)
     xb=-(signed(trig[2048+277]*q-cam[1]-0x10000000)>>4);yb=signed(trig[3072+277]*q-cam[2]+0x20100000)>>11
     ax=xb-xs*81+(w//2)*sx;ay=yb-ys*81+(w//2)*sy;sx*=step;sy*=step
     footprint=max(abs(sx),abs(sy)*128);lev=sum(footprint>=t for t in [43691,87382,174763,349526]);row=bytearray()
     for x in range(0,w,step):
      ix=(ax&0xffffffff)>>16;ix=ix-65536 if ix&32768 else ix;idx=((ay&0x7fe00)+ix)&0x7ffff
      value=lut[texture[idx]] if lev==0 else mips[([0,0,131072,163840,172032][lev])+((idx>>(2*lev))&((0x7ffff>>(2*lev))&~((512>>lev)-1)))+((idx>>lev)&((512>>lev)-1))]
      row+=bytes([value])*min(step,w-x);ax-=sx;ay-=sy
    if lev:levels.extend(range(y,min(y+step,h)))
    for yy in range(y,min(y+step,h)):expected[yy*p[2]:yy*p[2]+w]=row
   assert bytes(output)==expected,(w,h,horizon,step)
   reports.append({'width':w,'height':h,'horizon':horizon,'sampling':step,'filtered_rows':[min(levels),max(levels)] if levels else [],'oracle_exact':True})
(R/'analysis/filter-extra-resolution-verification.json').write_text(json.dumps(reports,indent=2)+'\n');print('48 variable-resolution/horizon/sampling cases match independent mip oracle, including odd edges and pitch guards')
