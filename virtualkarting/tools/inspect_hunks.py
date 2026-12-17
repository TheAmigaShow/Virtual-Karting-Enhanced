from pathlib import Path
import struct,json,hashlib
from capstone import *
ROOT=Path(__file__).resolve().parents[1]
md=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020);md.skipdata=True
for name in ['VK','VirtualKartingAGA.Slave']:
 b=(ROOT/'original/VirtualKartingAGA'/name).read_bytes();pos=0
 def u32():
  global pos
  v=struct.unpack_from('>I',b,pos)[0];pos+=4;return v
 assert u32()==1011
 assert u32()==0
 count,first,last=u32(),u32(),u32();sizes=[u32() for _ in range(last-first+1)]
 out={'file':name,'sha256':hashlib.sha256(b).hexdigest(),'sizes':sizes,'hunks':[]}; idx=0
 while pos<len(b):
  start=pos;tag=u32();kind=tag&0x3fffffff
  if kind in [1001,1002,1003]:
   size=u32()*4;data=b[pos:pos+size] if kind!=1003 else b''
   h={'index':idx,'kind':kind,'offset':pos,'size':size};out['hunks'].append(h)
   (ROOT/'analysis'/f'{name}.hunk{idx}.bin').write_bytes(data)
   if kind!=1003:pos+=size
   if kind==1001:
    (ROOT/'analysis'/f'{name}.hunk{idx}.asm').write_text('\n'.join(f'{i.address:08x}: {i.bytes.hex():24} {i.mnemonic:12} {i.op_str}' for i in md.disasm(data,0))+'\n')
  elif kind==1004:
   rel=[]
   while (n:=u32()):
    target=u32();rel.append({'target':target,'offsets':[u32() for _ in range(n)]})
   out['hunks'][-1]['relocations']=rel
  elif kind==1010:idx+=1
  else:
   out['unparsed']={'offset':start,'tag':tag,'remaining':len(b)-start};break
 out['parsed_bytes']=pos
 (ROOT/'analysis'/f'{name}.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
