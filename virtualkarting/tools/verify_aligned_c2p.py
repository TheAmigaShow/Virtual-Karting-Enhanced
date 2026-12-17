"""Aligned executable copy must preserve bytes/pixels and flush before use."""
from pathlib import Path
import struct,random,json,hashlib
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
g=Game('VK-Sampler-AGA');u=g.u;code=bytes(u.mem_read(0x10000,65536));init,ptr,storage,original,length,offset=struct.unpack_from('>6I',code,code.index(b'VKAC')+4)
from cpu_hunks import load_hunks
_,bases=load_hunks(R/'build/VK-Sampler-AGA',memory_size=0x1000000)
header=(R/'build/VK-Sampler-AGA').read_bytes();size_flags=struct.unpack_from('>I',header,20+4*bases.index(storage))[0]
assert size_flags&0x80000000 and (size_flags&0x3fffffff)*4==512
g.put(4,0xe10000);flush=[]
def cache(u,pc,size,data):
 flush.append(1);sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,struct.unpack('>I',u.mem_read(sp,4))[0]);u.reg_write(UC_M68K_REG_A7,sp+4)
u.hook_add(UC_HOOK_CODE,cache,begin=0xe10000-636,end=0xe10000-636)
u.mem_write(storage-16,b'Z'*(512+32));g.call(init);entry=struct.unpack('>I',u.mem_read(ptr,4))[0]
assert flush==[1] and (entry+offset)%16==0 and storage<=entry and entry+length<=storage+512
assert bytes(u.mem_read(entry,length))==bytes(u.mem_read(original,length))
assert bytes(u.mem_read(storage-16,16))==b'Z'*16 and bytes(u.mem_read(storage+512,16))==b'Z'*16
# Every possible even storage alignment is covered by the placement formula.
for base in range(0x10000,0x10010,2):
 e=((base+offset+15)&~15)-offset;assert base<=e and e+length<=base+512 and (e+offset)%16==0
rng=random.Random(3030)
for pixels in [bytes(16000),bytes([255])*16000,bytes(range(256))*62+bytes(range(128)),rng.randbytes(16000)]:
 expected=bytearray(64000)
 for i,p in enumerate(pixels):
  y,x=divmod(i,160)
  for plane in range(8):
   if p&(1<<plane):
    at=plane*8000+y*80+x//4;bits=3<<(6-x%4*2);expected[at]|=bits;expected[at+40]|=bits
 u.mem_write(0xc00000,pixels);u.mem_write(0xd00000-16,b'Z'*16+bytes(64000)+b'Z'*16)
 u.reg_write(UC_M68K_REG_A0,0xc00000);u.reg_write(UC_M68K_REG_A1,0xd00000);g.call(entry)
 assert bytes(u.mem_read(0xd00000,64000))==bytes(expected)
 assert bytes(u.mem_read(0xd00000-16,16))==b'Z'*16 and bytes(u.mem_read(0xd00000+64000,16))==b'Z'*16
out=dict(binary_sha256=hashlib.sha256((R/'build/VK-Sampler-AGA').read_bytes()).hexdigest(),copied_bytes=length,fast_only_hunk=True,hot_loop_alignment=16,all_even_storage_alignments=True,independent_pixel_cases=4,flush_called=True,guards=True)
(R/'analysis/aligned-c2p-verification.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
