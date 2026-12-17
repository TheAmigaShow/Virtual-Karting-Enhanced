import csv,math
from rivals import *
def test(track,bank,h,t):
 drivers=group(h,t,4)
 x,y,a=pose(drivers[-1])
 theta=math.tau*a/1024
 cam=track,x-25*math.sin(theta),y+25*math.cos(theta),a
 d,c,r=trace(*cam,rivals=drivers)
 dk=[e for e in c if e[0]=='0x14e18' and e[1]==11]
 n=len(dk)
 assert n and all(v[0]==d[-1][0][0] for v,p in d[-n:])
 # Distinct sentinel so even pixels with index 170 are counted.
 def layer(ops):
  lo=composite(ops,1,bytes(16000))
  hi=composite(ops,1,b'\xff'*16000)
  return {i:v for i,v in enumerate(lo) if v==hi[i]}
 world=layer(d[:-n])
 seen=set()
 overlap=scenery=0
 for draw in d[-n:]:
  mask=layer([draw])
  overlap+=len(seen.intersection(mask))
  scenery+=len(world.keys() & mask.keys())
  seen.update(mask)
 q=composite(d,1,b'\xaa'*16000)
 diff=sum(a!=b for a,b in zip(q,r))
 reverse=composite(d[:-n]+d[-n:][::-1],1,b'\xaa'*16000)
 return [track,bank,t,n,len(seen),overlap,scenery,sum(a!=b for a,b in zip(reverse,r)),diff]
rows=[]
for track in range(6):
 for bank in 'HL':
  h=replay(track,bank,1010)
  for t in range(0,960,120):rows.append(test(track,bank,h,t))
with open('pack-tests.csv','w') as f:
 w=csv.writer(f);w.writerow('track bank tick projected_karts kart_pixels kart_overlaps scenery_overlaps reversed_differences mismatches'.split());w.writerows(rows)
print('totals',list(map(sum,zip(*(row[3:] for row in rows)))))
print('views', [sum(row[i]>0 for row in rows) for i in range(3,9)])
assert not any(row[-1] for row in rows)
