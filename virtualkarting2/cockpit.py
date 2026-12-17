from pack import *
import math
h=replay(1,'H',220)
def location(i):return pose(h[i][-1])[:2]
def camera(i):
 x,y=location(i)
 xx,yy=location(i+12)
 theta=math.atan2(xx-x,y-yy)
 dist=27+6*math.cos(i*.065)
 side=-6*math.cos(i*.082)
 return 1,x-dist*math.sin(theta)+side*math.cos(theta),y+dist*math.cos(theta)+side*math.sin(theta),round(theta*1024/math.tau)%1024
from overlays import Overlay,tracklut,palette
import csv
rgb=[palette[i:i+3] for i in range(0,768,3)]
ov=Overlay()
rows=[]
with open('cockpit.rgb','wb') as f:
 for t in range(150):
  record=h[t][-1]
  speed=struct.unpack_from('>i',record,16)[0]//73
  gear=5
  rpm=speed*112
  bg=render(camera(t),group(h,t,4)).translate(tracklut)
  for k in range(2):
   gas,brake,steer=ov.controls(t<60 or t>=89,63<=t<83,126<=t<135,59<=t<114)
  result=ov.compose(bg,None,speed,gear,rpm,2750-2*t,verify=True)
  rows.append([t,gas,brake,steer,ov.pose,speed])
  f.write(b''.join(rgb[p] for p in result))
assert set(r[4] for r in rows)==set(range(5))
assert {0,-256,256}<=set(r[3] for r in rows)
with open('controls.csv','w') as f:
 w=csv.writer(f);w.writerow('frame throttle brake steering pose speed'.split());w.writerows(rows)
