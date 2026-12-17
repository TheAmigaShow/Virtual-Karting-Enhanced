"""Extract palette and build explicitly approximate track-map color previews.
The previews average eight super-hires phases per byte, then normalize white.
They are NOT captured gameplay or a cycle-accurate Amiga display simulation.
"""
from pathlib import Path
import struct,json,zlib
R=Path(__file__).resolve().parents[1];out=R/'analysis'
b=(out/'unpacked.hunk24.bin').read_bytes()
high=[struct.unpack_from('>H',b,0xa6+i*4)[0] for i in range(8)]
low=[struct.unpack_from('>H',b,0xca+i*4)[0] for i in range(8)]
colors=[tuple((((h>>s)&15)<<4)|((l>>s)&15) for s in (8,4,0)) for h,l in zip(high,low)]
assert colors==[(255,0,0),(255,128,0),(255,255,0),(0,255,0),(0,255,255),(0,128,255),(0,0,255),(255,0,255)]
# Three fixed bitplanes 55/33/0f produce palette indices 0..7, in order.
for phase in range(8):
 index=sum(((p>>(7-phase))&1)<<plane for plane,p in enumerate([0x55,0x33,0x0f]))
 assert index==phase
sums=[tuple(sum(colors[phase][c] for phase in range(8) if v&(128>>phase)) for c in range(3)) for v in range(256)]
# Explicit reference policies: phase average vs white-normalized phase average.
average=[tuple((x+4)//8 for x in rgb) for rgb in sums]
normalized=[tuple((x*255+sums[255][c]//2)//sums[255][c] for c,x in enumerate(rgb)) for rgb in sums]
(out/'color-model.json').write_text(json.dumps({'status':'palette bytes verified; spatial-average interpretation and normalization require full-display validation','phase_colors_rgb':colors,'phase_average_rgb':average,'white_normalized_rgb':normalized},indent=2)+'\n')
(out/'candidate-palette.rgb').write_bytes(bytes(v for rgb in normalized for v in rgb))
def png(path,w,h,pixels):
 def chunk(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
 raw=b''.join(b'\0'+pixels[y*w*3:(y+1)*w*3] for y in range(h))
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
for i in range(3):
 tex=(out/f'track{i}.decoded.bin').read_bytes()[:0x80000]
 png(out/f'track{i}-color-study.png',512,1024,bytes(c for v in tex for c in normalized[v]))
print('PASS: recovered 8 phase colors and 256-entry candidate lookup table; wrote three labeled-by-filename color studies.')
