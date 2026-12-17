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
palette=Path('../virtualkarting/analysis/candidate-palette.rgb').read_bytes()
rgb=[palette[i:i+3] for i in range(0,768,3)]
with open('drive.rgb','wb') as f:
 for t in range(150):
  buf=render(camera(t),group(h,t,4))
  f.write(b''.join(rgb[p] for p in buf))
