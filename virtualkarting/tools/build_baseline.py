"""Build a diagnostic DOS baseline, retaining the game's original rendering.
Uses the supplied WHDLoad slave's protection/integrity compatibility patches.
The timing workaround is diagnostic only (fixed one-tick update).
"""
from pathlib import Path
import struct,json
R=Path(__file__).resolve().parents[1]
b=(R/'analysis/VK.unpacked').read_bytes();out=bytearray();p=0;idx=0
patches={0x6320:'7001',0x4aa8:'70047200',0x4ba6:'70047200',0xd32a:'60',0xd404:'78037a00',0x61c6:'6000008a'}
def read():
 global p
 v=struct.unpack_from('>I',b,p)[0];p+=4;return v
def emit(v):out.extend(struct.pack('>I',v))
assert read()==1011;emit(1011)
assert read()==0;emit(0)
n,first,last=read(),read(),read()
for v in (n,first,last):emit(v)
for _ in range(last-first+1):emit(read())
while p<len(b):
 tag=read();emit(tag);kind=tag&0x3fffffff
 if kind in (1001,1002,1003):
  size=read();emit(size)
  if kind!=1003:
   data=bytearray(b[p:p+size*4]);p+=size*4
   if idx==0:
    for off,hexdata in patches.items():data[off:off+len(hexdata)//2]=bytes.fromhex(hexdata)
   out.extend(data)
 elif kind==1004:
  while (count:=read()):
   target=read();offsets=[read() for _ in range(count)]
   if idx==0:offsets=[off for off in offsets if not any(off<a+len(v)//2 and off+4>a for a,v in patches.items())]
   if offsets:
    emit(len(offsets));emit(target)
    for off in offsets:emit(off)
  emit(0)
 elif kind==1010:idx+=1
 else:raise ValueError(hex(kind))
assert idx==n
(R/'build/VK-Diagnostic').write_bytes(out)
(R/'analysis/baseline-patches.json').write_text(json.dumps({'patches':{hex(k):v for k,v in patches.items()},'rendering':'original','timing':'fixed one tick, diagnostic only'},indent=2)+'\n')
print('Built diagnostic DOS baseline:',len(out),'bytes')
