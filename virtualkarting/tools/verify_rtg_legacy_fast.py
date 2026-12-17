"""Verify low-resolution dispatch against the preserved RTG milestone."""
from pathlib import Path
import struct,json
from unicorn import UC_HOOK_CODE
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
a=Game('VK-Intro-RTG');b=Game('VK-Viewport-RTG-Internal')
# Locate the explicit routing metadata, not an opcode pattern.
raw=bytes(b.u.mem_read(0x10000,65536));tag=raw.index(b'VKRV');flag,_,_,_=struct.unpack_from('>4I',raw,tag+4);b.u.mem_write(flag,b'\xff')
results=[]
for track in range(3):
 for view in [0,1]:
  for g in [a,b]:g.scene(track,1,view)
  for mode in [0,1]:
   counts=[]
   for g in [a,b]:
    g.u.mem_write(g.res[0],bytes([mode]));g.call(g.render)
    n=[0];hook=g.u.hook_add(UC_HOOK_CODE,lambda *args:n.__setitem__(0,n[0]+1));g.u.ctl_remove_cache(0,0x1000000);g.call(g.render);g.u.hook_del(hook);counts.append(n[0])
   assert a.pixels()==b.pixels(),(track,view,mode)
   results.append(dict(track=track,view=view,mode=mode,pixels_identical=True,old_instructions=counts[0],new_instructions=counts[1],extra_instructions=counts[1]-counts[0]))
(R/'analysis/rtg-legacy-fast-verification.json').write_text(json.dumps(results,indent=2)+'\n')
print('12 low-resolution cases pixel-identical; dispatch overhead instructions:',sorted(set(r['extra_instructions'] for r in results)))
