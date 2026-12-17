"""Decode VK's packed hunk stream, transcribed from the supplied loader.
Offsets refer to VK file bytes. No original input files are modified.
"""
from pathlib import Path
import struct,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
b=(ROOT/'original/VirtualKartingAGA/VK').read_bytes();p=0x2f4

def word():
 global p
 n=struct.unpack_from('>I',b,p)[0];p+=4;return n

count=word()+1
assert count==29
sizes=[word() for _ in range(count)]
assert p==0x36c

def decompress(size):
 bits=0;remaining=0;out=bytearray()
 def get(n):
  nonlocal bits,remaining
  value=0
  for _ in range(n):
   if remaining==0:bits=word();remaining=32
   value=(value<<1)|((bits>>31)&1);bits=(bits<<1)&0xffffffff;remaining-=1
  return value
 while len(out)<size:
  if get(1)==0:
   if get(1)==0:
    length=get(3)+1
    out.extend(get(8) for _ in range(length));continue
   length=2;distance=get(8)+2
  else:
   t=get(2)
   if t<2:length=t+3;distance=get(9+t)+length
   elif t==2:length=get(8)+3;distance=get(12)+3
   else:
    length=get(8)+9
    out.extend(get(8) for _ in range(length));continue
  assert 0<distance<=len(out),(p,len(out),distance)
  for _ in range(length):out.append(out[-distance])
 assert len(out)==size,(len(out),size)
 return bytes(out)

result=bytearray()
def put(n):result.extend(struct.pack('>I',n))
for n in [1011,0,count,0,count-1]:put(n)
for s in sizes:put(((s&0xffffff)//4)|((s<<5)&0xc0000000))
meta=[]
for idx,s in enumerate(sizes):
 size=s&0xffffff;start=p;present=word();rels=[]
 put(1001 if present else 1003);put(size//4)
 data=decompress(size) if present and size else b''
 result.extend(data)
 if present:
  while (n:=word()):
   target=word();offsets=[word() for _ in range(n)]
   assert target<count
   assert all(x+4<=size for x in offsets)
   rels.append({'target':target,'offsets':offsets})
  if rels:
   put(1004)
   for r in rels:
    put(len(r['offsets']));put(r['target'])
    for x in r['offsets']:put(x)
   put(0)
 put(1010)
 (ROOT/'analysis'/f'unpacked.hunk{idx:02}.bin').write_bytes(data)
 meta.append({'index':idx,'size':size,'flags':s>>24,'present':bool(present),'packed_start':start,'packed_end':p,'sha256':hashlib.sha256(data).hexdigest(),'relocations':rels})
 print(idx,hex(size),'CODE/DATA' if present else 'BSS',hex(start),hex(p),len(rels))
assert p<=len(b)
(ROOT/'analysis/VK.trailing.bin').write_bytes(b[p:])
(ROOT/'analysis/VK.unpacked').write_bytes(result)
(ROOT/'analysis/unpacked.json').write_text(json.dumps(meta,indent=2)+'\n')
print('Decoded packed program through:',hex(p),'; trailing bytes:',len(b)-p,'; reconstructed hunk file:',len(result),'bytes')
