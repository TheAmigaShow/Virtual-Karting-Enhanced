"""Independent integer reference for native perspective and curved sky sampling."""
from pathlib import Path
import ctypes as C,subprocess,struct,json,math
R=Path(__file__).resolve().parents[1]
subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-shared','-fPIC','prototype/rtg_layout.c','-o','build/rtg_scene_host.so'],cwd=R,check=True)
lib=C.CDLL(str(R/'build/rtg_scene_host.so'));U=C.c_ubyte;I=C.c_int32
orig=json.loads((R/'analysis/sky-sampling-map.json').read_text())['offsets']
trig=struct.unpack('>4096i',(R/'build/race-trig.bin').read_bytes()[:16384]);ctrig=(I*4096)(*trig)
tex=(R/'build/race-texture.bin').read_bytes();assert len(tex)==524288
ctex=(U*len(tex)).from_buffer_copy(tex)
lut=bytes((x*73+19)&255 for x in range(256));clut=(U*256).from_buffer_copy(lut)
sky=bytes((x//5+y*7)&255 for y in range(71) for x in range(640));csky=(U*len(sky)).from_buffer_copy(sky)
def s32(n):return (n+2**31)%2**32-2**31
def div(a,b):return (abs(a)//abs(b))*(-1 if (a<0)!=(b<0) else 1)
def oracle(w,h,cam,step,mode,skymap):
 horizon,cx,cy,num,angle=cam;angle&=1023;pitch=(w+15)&~15;out=bytearray([165])*(pitch*h+32)
 for y in range(0,h,step):
  den=(101-2*horizon)*h-200*y
  skyrow=119+horizon-(199-y*200//h)//2
  if den<0:
   q=div(num*2*h,den);ys=s32(trig[angle]*q)>>11;xs=s32(trig[1024+angle]*q)>>4
   xb=-(s32(trig[2048+angle]*q-cx-0x10000000)>>4);yb=s32(trig[3072+angle]*q-cy+0x20100000)>>11
   sx=div(xs*120,h);sy=div(ys*120,h)
   ax=xb-xs*81+(w//2)*sx;ay=yb-ys*81+(w//2)*sy
  for x in range(0,w,step):
   if den<0:
    xx=(ax-x*sx)&0xffffffff;yy=(ay-x*sy)&0xffffffff;ix=xx>>16
    if ix>=32768:ix-=65536
    value=lut[tex[((yy&0x7fe00)+ix)&0x7ffff]]
   elif mode==2:
    value=lut[sky[max(0,min(70,skyrow))*640+((angle+1)//2+skymap[x])%512]]
   else:value=lut[6 if skyrow-20<49 else 7 if skyrow-20==49 else 14]
   for yy in range(y,min(y+step,h)):
    out[yy*pitch+x:yy*pitch+min(x+step,w)]=bytes([value])*min(step,w-x)
 return out
reports=[]
for w,h,cam,mode in [(320,240,(0,123456,765432,7000,0),2),(854,480,(12,-345678,789012,14000,1023),2),(641,481,(-20,0,0,28000,371),1),(1280,720,(50,100,200,7000,750),2)]:
 p=(I*11)();assert lib.rtg_layout_make(p,w,h);mapping=(I*w)();lib.rtg_sky_map(p,mapping)
 assert list(mapping)==sorted(mapping)
 for x in range(w):
  num=(x-w//2)*240;legacy=160+div(num,h)
  expected=orig[legacy//2] if 0<=legacy<320 else (-1 if num<0 else 1)*max(0,round(80*(math.atan(min(4096,abs(num)*512//(160*h))/512)-math.pi/4)))+(0 if num<0 else 126)
  assert mapping[x]==expected
 frames=[]
 for step in [1,2]:
  out=(U*(p[3]+32))(*([165]*(p[3]+32)));camera=(I*5)(*cam)
  lib.rtg_scene_background(p,out,camera,ctrig,ctex,clut,csky,71,mapping,mode,step)
  assert bytes(out)==oracle(w,h,cam,step,mode,mapping)
  frames.append(bytes(out))
 for y in range(h):
  for x in range(w):assert frames[1][y*p[2]+x]==frames[0][(y//2*2)*p[2]+x//2*2]
 reports.append(dict(width=w,height=h,horizon=cam[0],heading=cam[4],mode=mode,reference_exact=True,solid_2x2_matches_samples=True,guards_pitch=True))
# Equal-height wide view must retain the central projection and sky samples.
for w in [640,854]:
 p=(I*11)();lib.rtg_layout_make(p,w,480);m=(I*w)();lib.rtg_sky_map(p,m)
 out=(U*p[3])();camera=(I*5)(0,123456,765432,7000,300)
 lib.rtg_scene_background(p,out,camera,ctrig,ctex,clut,csky,71,m,2,1)
 if w==640:small=bytes(out);sm=list(m)
 else:
  assert list(m)[107:747]==sm
  for y in range(480):assert bytes(out[y*p[2]+107:y*p[2]+747])==small[y*640:(y+1)*640]
(R/'analysis/rtg-scene-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('Native scene oracle, horizon/heading extremes, odd edges, 2x2 and wide crop PASS')
