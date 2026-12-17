"""Independent exact full/low span oracles: signed steps, wrap, guards and ABI."""
import struct,random,json,hashlib
from pathlib import Path
from unicorn.m68k_const import *
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
g=Game('VK-Sampler-AGA');u=g.u;code=bytes(u.mem_read(0x10000,65536));api=struct.unpack_from('>27I',code,code.index(b'VKSP')+4)
rng=random.Random(303030);tex=rng.randbytes(0x80000);u.mem_write(0xc00000,tex)
checks=0
signed=lambda v:(v+0x80000000)%0x100000000-0x80000000
for mode,pc in [(0,api[14]),(1,api[15])]:
 for i in range(1200):
  x,y,dx,dy=[rng.randrange(2**32) for _ in range(4)]
  if i<64:
   dx=[0,1,0xffffffff,0x7fffffff,0x80000000,0x80000001,3,0xfffffffd][i%8];dy=[0,1,0xffffffff,0x7fffffff,0x80000000,0x80000001,3,0xfffffffd][i//8]
  dest=0xd00000+i%4;size=160 if mode else 320
  u.mem_write(dest-16,b'Z'*16+bytes(size)+b'Z'*16)
  preserved={UC_M68K_REG_D6:dy,UC_M68K_REG_D7:dx,UC_M68K_REG_A1:0xc00000,UC_M68K_REG_A4:0x123456,UC_M68K_REG_A5:0x456789,UC_M68K_REG_A6:0xabcde}
  for reg,v in {**preserved,UC_M68K_REG_D0:x,UC_M68K_REG_D1:y,UC_M68K_REG_A0:dest}.items():u.reg_write(reg,v)
  g.call(pc);expected=[]
  def sample(x,y):return tex[((y&0x7fe00)+signed(x)//65536)&0x7ffff]
  for p in range(160):
   x=(x-dx)&0xffffffff;y=(y-dy)&0xffffffff;expected.append(sample(x,y))
   if not mode:expected.append(sample((x-(signed(dx)//2))&0xffffffff,(y-(signed(dy)//2))&0xffffffff))
  assert bytes(u.mem_read(dest,size))==bytes(expected),(mode,i)
  assert bytes(u.mem_read(dest-16,16))==b'Z'*16 and bytes(u.mem_read(dest+size,16))==b'Z'*16
  assert u.reg_read(UC_M68K_REG_D0)==x and u.reg_read(UC_M68K_REG_D1)==y
  assert u.reg_read(UC_M68K_REG_A0)==dest+size
  for reg,v in preserved.items():assert u.reg_read(reg)==v,(mode,i,reg)
  checks+=1
assert bytes(u.mem_read(0xc00000,len(tex)))==tex
out=dict(binary_sha256=hashlib.sha256((R/'build/VK-Sampler-AGA').read_bytes()).hexdigest(),spans=checks,pixels_exact=True,guards=True,source_unchanged=True,registers=True,odd_signed_steps_and_full_wrap=True)
(R/'analysis/sampler-kernels-verification.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
