"""Compare the actual unit 1 ADCMD_PERVOL commands over a scripted drive."""
import sys
from pathlib import Path
adapter=Path('test_requests.py').read_text().split('put(keys,0xff000000)')[0]
def run(folder):
 d={}
 exec(adapter.replace("R/'build'/",f"R/'{folder}'/"),d)
 put,keys,call,step,update=[d[k] for k in ['put','keys','call','step','update']]
 values=[]
 for i in range(650):
  if i in (0,351):put(keys,0xff000000)
  if i==161:put(keys,0x00ff0000)
  call(step);call(update)
  values.append(next((p,v) for channel,p,v in reversed(d['pervol']) if channel==1))
 return values
a=run('build/VK2-Preview-03')
b=run('build')
assert [v for p,v in a]==[v for p,v in b]
assert a[0]==b[0] and a[320]==b[320]
for start,end in [(0,650),(436,505)]:
 for seq in [a,b]:
  changes=[abs(seq[t][0]-seq[t-1][0]) for t in range(start+1,end)]
  print(sys.argv[1],start,end,'03' if seq is a else '04','peak period step',max(changes),'rms',round((sum(c*c for c in changes)/len(changes))**.5,2))
 assert max(abs(b[t][0]-b[t-1][0]) for t in range(start+1,end))<max(abs(a[t][0]-a[t-1][0]) for t in range(start+1,end))
