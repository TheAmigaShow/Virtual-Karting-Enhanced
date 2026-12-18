from physics import Player
from scenery import trace,composite
from frame import terrain
from overlays import palette,tracklut
from pathlib import Path
import csv
def keys(t):
 return (not (221<=t<237),223<=t<237,5<=t<10,53<=t<58 or 231<=t<276)
def image(g):
 s=g.state()
 cam=g.track,256+s[3]/2**20,512-s[4]/2**20,s[5]
 draws,counts,ref=trace(*cam,horizon=s[6],rivals=g.opponents())
 assert composite(draws,1,b'\xaa'*16000)==ref
 draws,_,_=trace(*cam,horizon=s[6],rivals=g.opponents(),depth_sort=True)
 buf=composite(draws,2,terrain(cam,2,s[6]))
 bg=b''.join(buf[j:j+320] for j in reversed(range(0,len(buf),320))).translate(tracklut)
 result=g.paint(bg,verify=True)
 assert g.state()==s
 return result
def trial(video=False):
 g=Player()
 rgb=[palette[i:i+3] for i in range(0,768,3)]
 with open('player.csv','w') as f:
  w=csv.writer(f)
  w.writerow('tick gas brake left right x y heading camera_x camera_y camera_angle horizon velocity rpm gear steering position remaining lap_ticks lap'.split())
  for t in range(320):
   k=keys(t)
   s=g.step(*k)
   w.writerow([t,*map(int,k),*s,g.val(0x7920)])
   if t%20==0:print(t,round(256+s[0]/2**20),round(512-s[1]/2**20),s[5:12],g.val(0x7920))
   if video and t%2==1:
    yield b''.join(rgb[i] for i in image(g))
if __name__=='__main__':
 import sys
 video='--video' in sys.argv
 if video:
  with open('player.rgb','wb') as out:
   for frame in trial(True):out.write(frame)
 else:list(trial())
