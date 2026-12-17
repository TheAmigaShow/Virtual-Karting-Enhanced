"""Assert original ground texture is unchanged during representative driving."""
from pathlib import Path
import struct
from unicorn import UC_HOOK_MEM_WRITE
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
g=Game('VK-Ground-AGA');writes=[]
for track in range(3):
 g.scene(track,1,0);g.u.mem_write(g.res[0],b'\1');g.put(g.due,1)
 addr=struct.unpack('>I',g.u.mem_read(g.main+0xc83e,4))[0]
 h=g.u.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,size,v,d:writes.append((p,size)),begin=addr,end=addr+0x7ffff)
 for frame in range(200):
  g.u.mem_write(g.keys,bytes([255,0,255 if 50<=frame<70 else 0,255 if 130<=frame<150 else 0]));g.call(g.render)
 g.u.hook_del(h)
assert not writes,writes[:10]
print('No ground-texture writes in 600 driving ticks across three tracks')
