from overlays import *
import csv,hashlib
o=Overlay()
bg=bytes(range(256))*250
rows=[]
for height in [7000,14000,28000]:
 for pose in range(5):
  for j in range(6):
   visible=j!=5
   result=o.compose(bg,pose,[0,9,50,99,110,150][j],j+1,[0,500,8000,8001,15249,15500][j],[0,49,50,499,500,2999][j],j+1,height,[0,5,10,-3,0,0][j],visible)
   assert set(ch for ch,*_ in o.segments)>={0,1,2,3,5} and len(o.pairs)==({7000:3,14000:2,28000:1}[height] if visible else 0),(height,pose,j,o.pairs,o.segments)
   rows.append([height,pose,j+1,visible,len(o.pairs),hashlib.sha256(result).hexdigest()])
   if j==0 and height==7000:
    Path('pose%d.rgb'%pose).write_bytes(b''.join(palette[3*i:3*i+3] for i in result[-320*42:]))
with open('overlay-tests.csv','w') as f:
 w=csv.writer(f);w.writerow('height pose gear visible pairs sha256'.split());w.writerows(rows)
print(len(rows),'passed')
