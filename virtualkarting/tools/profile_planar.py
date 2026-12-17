"""Fixed-scene C2P/overlay instructions and CPU planar byte traffic."""
from pathlib import Path
import struct,json,hashlib
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_MEM_READ
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
results=[];pixels=[]
for name in ['VK-Compose-AGA','VK-Planar-AGA']:
 g=Game(name);g.scene(1,1,0);g.u.mem_write(g.res[0],b'\1');g.call(g.render);phases={}
 for overlay in [False,True]:
  g.u.mem_write(g.fly,b'\0' if overlay else b'\xff');g.u.reg_write(UC_M68K_REG_A1,0xd00000)
  stats={'instructions':0,'planar_read_bytes':0,'planar_write_bytes':0}
  def access(u,kind,addr,n,value,data):
   if 0xd00000<=addr<0xd00000+64000:stats['planar_read_bytes' if kind==UC_MEM_READ else 'planar_write_bytes']+=n
  h=g.u.hook_add(UC_HOOK_CODE,lambda *a:stats.__setitem__('instructions',stats['instructions']+1))
  m=g.u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,access)
  g.u.ctl_remove_cache(0,0x1000000);g.call(g.c2p);g.u.hook_del(h);g.u.hook_del(m)
  phases['total' if overlay else 'conversion']=stats
  if overlay:pixels.append(bytes(g.u.mem_read(0xd00000,64000)))
 phases['overlay_difference']={k:phases['total'][k]-phases['conversion'][k] for k in stats}
 results.append(dict(name=name,sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),stages=phases))
assert pixels[0]==pixels[1]
report=dict(scope='CPU instructions and byte accesses, not 68030 cycles or Chip bus transactions; overlay difference includes branch/call overhead',results=results)
(R/'analysis/planar-costs-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
