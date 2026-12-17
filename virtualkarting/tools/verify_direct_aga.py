"""Direct planar output must equal the previous chunky composite pixel-for-pixel."""
from pathlib import Path
import json,hashlib,struct
R=Path(__file__).resolve().parents[1]
s=(R/'tools/verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
base=Game('VK-Performance-AGA');g=Game('VK-Direct-AGA');results=[]
def decoded(g):
 g.u.reg_write(UC_M68K_REG_A1,0xd00000);g.call(g.c2p)
 p=bytes(g.u.mem_read(0xd00000,64000))
 return bytes(sum(((p[b*8000+y*40+x//8]>>(7-x%8))&1)<<b for b in range(8)) for y in range(200) for x in range(320))
for t,c,view in [(t,c,v) for t in range(3) for c in range(2) for v in range(2)]:
 for x in [base,g]:x.scene(t,c,view);x.u.mem_write(x.res[0],b'\1');x.call(x.render)
 actual=decoded(g);expected=base.pixels()
 if actual!=expected:
  at=next(i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b)
  raise AssertionError((t,c,view,at%320,at//320,actual[at],expected[at]))
 # Switching back to full-resolution continues to match without stale pixels.
 for x in [base,g]:x.u.mem_write(x.res[0],b'\0');x.call(x.render)
 assert base.pixels()==g.pixels()
 results.append(dict(track=t,cc=125 if c else 100,view=view,sha256=hashlib.sha256(actual).hexdigest()))
 print(t,c,view,'PASS',flush=True)
# Natural timeout path must materialise the frozen background before results.
for x in [base,g]:
 x.u.mem_write(x.res[0],b'\1');x.put(x.main+0x57e4,-180);x.put(x.due,1);x.call(x.render)
 assert struct.unpack('>I',x.u.mem_read(x.phase,4))[0]==4
assert base.pixels()==g.pixels(),'results background'
# Animated steering and simulation: compare pictures and gameplay counters.
for x in [base,g]:x.scene(1,1,0);x.u.mem_write(x.res[0],b'\1');x.put(x.due,1)
for frame in range(300):
 keys=bytes([255,0,255 if 180<=frame<200 else 0,255 if 200<=frame<220 else 0])
 for x in [base,g]:x.u.mem_write(x.keys,keys);x.call(x.render)
 if frame in [0,150,180,200,220,299]:
  assert decoded(g)==base.pixels(),('animated',frame)
  for off in [0x75f0,0x7608,0x945c,0x941c]:assert bytes(g.u.mem_read(g.main+off,4))==bytes(base.u.mem_read(base.main+off,4))
print('Animated driving PASS',flush=True)
# Actual startup flyover, followed by skipping it back into gameplay.
base=Game('VK-Performance-AGA');g=Game('VK-Direct-AGA')
for x in [base,g]:
 x.u.mem_write(x.res[0],b'\1');x.u.mem_write(x.event,b'\x44');x.call(x.render)
 assert x.u.mem_read(x.fly,1)!=b'\0'
assert decoded(g)==base.pixels(),'flyover'
for x in [base,g]:x.u.mem_write(x.event,b'\x44');x.call(x.render)
assert decoded(g)==base.pixels(),'flyover skip'
print('Flyover and skip PASS',flush=True)
# Qualifying ends inside session_prepare, before another scene is drawn.
base=Game('VK-Performance-AGA');g=Game('VK-Direct-AGA')
for x in [base,g]:
 code=bytes(x.u.mem_read(0x10000,65536));modeptr=struct.unpack_from('>6I',code,code.index(b'VKMN')+4)[1]
 x.put(modeptr,0);x.scene(1,1,0);x.u.mem_write(x.res[0],b'\1');x.call(x.render)
 x.u.mem_write(x.event,b'\x44');x.call(x.render)
 assert struct.unpack('>I',x.u.mem_read(x.phase,4))[0]==4
assert base.pixels()==g.pixels(),'qualifying results background'
print('Qualifying results PASS',flush=True)
report=dict(binary_sha256=hashlib.sha256((R/'build/VK-Direct-AGA').read_bytes()).hexdigest(),cases=results,results_background_exact=True,animated_driving=True,flyover_and_skip=True,qualifying_results_exact=True)
(R/'analysis/direct-aga-verification.json').write_text(json.dumps(report,indent=2)+'\n')
