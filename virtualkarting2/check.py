from scenery import *
results=[]
for k in range(6):
 for idx in range(16):
  cam=(k,38 if not idx else (idx*71)%512,680 if not idx else (idx*171)%1024,idx*64)
  d,c,r=trace(*cam)
  q=composite(d,1,b'\xaa'*16000)
  diff=sum(a!=b for a,b in zip(r,q))
  results.append([*cam,c[0][2],sum(t=='0x14e18' for t,*_ in c),len(d),sum(t=='0x15be4' for t,*_ in c),16000-r.count(170),diff])
  if diff:print(results[-1])
import csv
with open('checks.csv','w') as f:
 w=csv.writer(f);w.writerow('track x y heading candidates projected parts clipped_in changed_pixels mismatches'.split());w.writerows(results)
print('totals',list(map(sum,zip(*results)))[4:])
