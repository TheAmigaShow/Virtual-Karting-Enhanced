"""Full 160x100 -> 320x200 expansion, exact independent oracle and guards."""
from pathlib import Path
import random,json
from unicorn.m68k_const import *
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
g=Game('VK-Compose-RTG');rng=__import__('random').Random(1059);cases=0
for pixels in [bytes(16000),bytes([255])*16000,bytes(range(256))*62+bytes(range(128)),rng.randbytes(16000)]:
 for alignment in [0,1,2,3]:
  dest=0xd00000+alignment;g.u.mem_write(g.res[2],pixels);g.u.mem_write(dest-16,b'Z'*16+bytes(64000)+b'Z'*16)
  g.u.reg_write(UC_M68K_REG_A0,g.res[2]);g.u.reg_write(UC_M68K_REG_A1,dest)
  before=[g.u.reg_read(r) for r in [UC_M68K_REG_D3,UC_M68K_REG_A2]]
  g.call(g.res[4]);expected=b''.join(b''.join(bytes([v,v]) for v in pixels[y*160:y*160+160])*2 for y in range(100))
  assert bytes(g.u.mem_read(dest,64000))==expected
  assert bytes(g.u.mem_read(dest-16,16))==b'Z'*16 and bytes(g.u.mem_read(dest+64000,16))==b'Z'*16
  assert bytes(g.u.mem_read(g.res[2],16000))==pixels
  assert g.u.reg_read(UC_M68K_REG_A0)==g.res[2]+16000 and g.u.reg_read(UC_M68K_REG_A1)==dest+64000
  assert [g.u.reg_read(r) for r in [UC_M68K_REG_D3,UC_M68K_REG_A2]]==before
  cases+=1
report=dict(cases=cases,pixels_exact=True,source_unchanged=True,guards=True,all_palette_indices=True,unaligned_destinations=True)
(R/'analysis/expand-groups-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
