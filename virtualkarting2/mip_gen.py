"""Build VK1 Extra ground levels from VK2's own decoded textures."""
from pathlib import Path
import numpy as np
import re
V=Path('../virtualkarting')
P=V/'work/track-stream/prototype'
pal=np.frombuffer((V/'build/integration-palette.rgb').read_bytes(),np.uint8).reshape(256,3).astype(np.int32)
lut=np.frombuffer((V/'build/race-track-lut.bin').read_bytes(),np.uint8)
def pack(data):
 out=bytearray()
 def copy(chunk):
  for j in range(0,len(chunk),128):
   part=chunk[j:j+128];out.append(len(part)-1);out.extend(part)
 pos=0
 for m in re.finditer(rb'(.)\1{2,128}',data,re.S):
  copy(data[pos:m.start()])
  out.extend((len(m[0])+126,m[0][0]))
  pos=m.end()
 copy(data[pos:])
 return out
for i in range(6):
 tex=lut[np.frombuffer(Path(f'track{i}.decoded.bin').read_bytes()[:524288],np.uint8)].reshape(1024,512)
 candidates=np.unique(tex)
 rgb=pal[tex]
 blob=b''
 for n in (2,4,8,16):
  flat=((rgb.reshape(1024//n,n,512//n,n,3).sum(axis=(1,3),dtype=np.int32)+n*n//2)//(n*n)).reshape(-1,3)
  unique,idx=np.unique(flat,axis=0,return_inverse=True)
  result=np.empty(len(unique),np.uint8)
  for j in range(0,len(unique),2048):
   d=unique[j:j+2048,None,:]-pal[candidates][None,:,:]
   result[j:j+2048]=candidates[(d*d).sum(axis=2).argmin(axis=1)]
  blob+=result[idx].tobytes()
 assert len(blob)==174080
 Path(f'build/track{i}.mips').write_bytes(blob)
 Path(f'build/track{i}.rle').write_bytes(pack(blob))
for name in ('ground_fast.s','span_low.s'):
 Path('native',name).write_text((P/name).read_text())
s=(V/'prototype/race_frame1x1.s').read_text().replace('ifd GROUND_FAST','ifd VK2_FILTER')
def ordered(source):
 assert source.count('        adda.l #84,a4')==1
 return source.replace('.object:\n        move.l a4,a0','.object:\n        move.l (a4),a0').replace('        adda.l #84,a4','        addq.l #8,a4').replace('pointer to 84-byte states','pointer to (part address, depth) pairs').replace('original submission order','stable far-to-near order')
Path('native/race_frame1x1.s').write_text(ordered(s).replace("include 'scene_low.s'","include 'vk2_low.s'"))
Path('native/vk2_low.s').write_text(ordered((V/'prototype/scene_low.s').read_text()))
s=(P/'mipmap.s').read_text()
Path('native/mip_select.s').write_text(s[s.index('mip_select:'):s.index('rtg_ground_mip1:')])
