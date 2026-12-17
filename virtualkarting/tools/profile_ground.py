"""Fixed-state before/after instruction counts, not hardware cycle timings."""
from pathlib import Path
import json,struct,hashlib
from unicorn import UC_HOOK_CODE
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
reports=[]
for mode in ['AGA','RTG']:
 results={}
 for name in [('VK-Direct-AGA' if mode=='AGA' else 'VK-Performance-RTG'),'VK-Ground-'+mode]:
  g=Game(name);counts={}
  for view in [0,1]:
   g.scene(1,1,view)
   for res in [0,1]:
    g.u.mem_write(g.res[0],bytes([res]));g.call(g.render)
    n=[0];h=g.u.hook_add(UC_HOOK_CODE,lambda *args:n.__setitem__(0,n[0]+1))
    g.u.ctl_remove_cache(0,0x1000000);g.call(g.render);g.u.hook_del(h)
    counts[f'{"3D" if view==0 else "2D"} {"2x2" if res else "1x1"}']=n[0]
  results[name]=counts
 reports.append(dict(backend=mode,counts=results))
report=dict(scope="Fixed-state executed instruction counts; not hardware cycles or FPS",results=reports)
(R/'analysis/ground-instructions.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
