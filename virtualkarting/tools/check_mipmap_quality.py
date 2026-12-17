"""Controlled sub-texel motion through captured-camera ground rows, not game FPS."""
from pathlib import Path
import struct,json
import numpy as np
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];b=(R/'build/snapshot_fast.bin').read_bytes()
cam=struct.unpack_from('>5i',b,0x8494);trig=struct.unpack_from('>4096i',b,0xd4460)
pal=np.frombuffer((R/'build/integration-palette.rgb').read_bytes(),np.uint8).reshape(256,3)
lut=np.frombuffer((R/'build/race-track-lut.bin').read_bytes(),np.uint8)
def s(x):x&=0xffffffff;return x-0x100000000 if x&0x80000000 else x
def div(a,b):return abs(a)//abs(b)*(-1 if (a<0)!=(b<0) else 1)
rows=[];report=[];animation=[]
for sample in [1,2]:
 params=[]
 for screeny in range(102,122,sample):
  row=199-screeny
  if sample==2:row-=row%2
  q=div(cam[3]*2,row-98-cam[0]*2)
  sy=s(trig[cam[4]]*q)>>11;sx=s(trig[1024+cam[4]]*q)>>4
  x=-(s(trig[2048+cam[4]]*q-cam[1]-0x10000000)>>4);y=s(trig[3072+cam[4]]*q-cam[2]+0x20100000)>>11
  footprint=max(abs(sx),abs(sy)*128)//(2 if sample==1 else 1);lev=2 if footprint>=0x20000 else 1 if footprint>=0x10000 else 0
  xx=[];yy=[]
  if sample==1:x-=sx//2;y-=sy//2
  for i in range(320//sample):
   dx=(sx-sx//2 if i%2==0 else sx//2) if sample==1 else sx
   dy=(sy-sy//2 if i%2==0 else sy//2) if sample==1 else sy
   x=s(x-dx);y=s(y-dy);xx.append(x);yy.append(y)
  params.append((np.array(xx,dtype=np.int64),np.array(yy,dtype=np.int64),lev))
 for track in range(3):
  tex=lut[np.frombuffer((R/f'build/session-track-{track}.bin').read_bytes()[0x5000:0x85000],np.uint8)]
  maps=np.frombuffer((R/f'work/mipmap/track-{track}.mips').read_bytes(),np.uint8)
  series=[[],[]]
  for phase in range(32):
   output=[[],[]]
   for xx,yy,level in params:
    x=((xx+phase*16384)&0xffffffff)>>16;x=np.where(x&32768,x-65536,x)
    idx=(((yy+phase*128)&0x7fe00)+x)&0x7ffff
    original=tex[idx]
    if level:
     mi=((idx>>(2*level))&((0x7ffff>>(2*level))&~((512>>level)-1)))+((idx>>level)&((512>>level)-1))
     filtered=maps[(131072 if level==2 else 0)+mi]
    else:filtered=original
    for j,v in enumerate([original,filtered]):output[j].extend([np.repeat(v,sample)]*sample)
   for j in [0,1]:series[j].append(np.array(output[j]))
  metrics=[]
  for seq in series:
   colors=pal[np.array(seq)].astype(np.float32);metrics.append(float(np.abs(colors[1:]-colors[:-1]).mean()))
  report.append({'track':track,'sampling':sample,'mean_rgb_temporal_delta_original':metrics[0],'mean_rgb_temporal_delta_mip':metrics[1],'reduction_percent':(1-metrics[1]/metrics[0])*100})
  if track==0 and sample==1:
   for a,c in zip(*series):
    im=Image.new('RGB',(1280,110),'#202020');d=ImageDraw.Draw(im)
    for col,(label,pixels) in enumerate([('Original',a),('Mipmaps',c)]):
     d.text((col*640+8,4),label+' - controlled sub-texel motion',fill='white')
     im.paste(Image.fromarray(pal[pixels]).resize((640,80),Image.Resampling.NEAREST),(col*640,25))
    animation.append(im)
summary={'scope':'Synthetic 32-phase quarter-texel XY movement, captured-camera ground rows102..121, original textures/palette. Excludes objects and scene motion. Mean absolute RGB frame-to-frame delta is a diagnostic, not a real-game shimmer guarantee.','results':report}
(R/'analysis/mipmap-motion-check.json').write_text(json.dumps(summary,indent=2)+'\n')
animation[0].save(R/'analysis/mipmap-motion-comparison.gif',save_all=True,append_images=animation[1:],duration=90,loop=0)
print(json.dumps(summary,indent=2))
