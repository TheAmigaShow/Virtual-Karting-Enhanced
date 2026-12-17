"""Small palette/bit-expansion tables; artwork is reused from embedded hunks 12/14."""
from pathlib import Path
import struct,json,subprocess
from collections import Counter
R=Path(__file__).resolve().parents[1]
data=(R/'analysis/unpacked.hunk12.bin').read_bytes()[0xfe00:]
pal=b''.join(data[64000+j*4+1:64000+j*4+4] for j in range(256))
subprocess.run(['convert',str(R/'artwork/enhanced-classic.png'),'-channel','A','-threshold','50%','+channel','-trim','+repage',
                '-resize','194x25!','-depth','8','RGBA:'+str(R/'build/enhanced-native.rgba')],check=True)
# Import the chosen ImageGen chrome wordmark as a masked indexed game asset.
# Reserve 12 neutral greys, selecting displaced colours by least weighted
# squared RGB error. Preserve bright creator-credit ink. Remap only displaced
# indices, so other title colours remain exact; gameplay palettes are unrelated.
original_pal=pal
pixels=bytes(sum(((data[p*8000+y*40+x//8]>>(7-x%8))&1)<<p for p in range(8)) for y in range(200) for x in range(320))
counts=Counter(pixels);colours=[tuple(pal[n*3:n*3+3]) for n in range(256)]
greys=[(v,v,v) for v in [16,32,48,64,80,96,112,136,160,184,216,248]]
distance=lambda a,b:sum((x-y)**2 for x,y in zip(a,b))
protected={pixels[y*320+x] for y in range(188,200) for x in range(225,320) if min(colours[pixels[y*320+x]])>=210}
remaining=set(range(256));reserved=[]
for grey in greys:
    costs={n:counts[n]*min(distance(colours[n],c) for c in [colours[k] for k in remaining if k!=n]+greys) for n in remaining-protected}
    chosen=min(costs,key=lambda n:(costs[n],n));reserved.append(chosen);remaining.remove(chosen)
new=list(colours)
for index,grey in zip(reserved,greys):new[index]=grey
remap=bytes(min(range(256),key=lambda k:distance(colours[n],new[k])) if n in reserved else n for n in range(256))
pal=bytes(c for colour in new for c in colour)
(R/'build/presentation-title-remap.bin').write_bytes(remap)
(R/'build/presentation-title.rgb').write_bytes(pal)
changed=sum(counts[n] for n in range(256) if new[remap[n]]!=colours[n])
report=dict(reserved_indices=reserved,grey_levels=[g[0] for g in greys],title_pixels_changed=changed,total_pixels=64000,creator_ink_indices_preserved=sorted(protected),scope='title only; before subtitle overlay')
(R/'analysis/presentation-palette.json').write_text(json.dumps(report,indent=2)+'\n')
rgba=(R/'build/enhanced-native.rgba').read_bytes();assert len(rgba)==194*25*4
cache={};overlay=bytearray()
for i in range(0,len(rgba),4):
    rgb=rgba[i:i+3];alpha=rgba[i+3]
    if rgb not in cache:
        cache[rgb]=min(reserved,key=lambda n:sum((rgb[c]-pal[n*3+c])**2 for c in range(3)))
    overlay.extend([255 if alpha>=128 else 0,cache[rgb]])
(R/'build/presentation-enhanced.bin').write_bytes(overlay)
publisher=(R/'analysis/unpacked.hunk12.bin').read_bytes()[:0xfe00]
publisher_pal=b''.join(publisher[64000+j*4+1:64000+j*4+4] for j in range(256))
(R/'build/presentation-identity.bin').write_bytes(bytes(range(256)))
for name,palette in [('publisher',publisher_pal),('title',pal),('credits',bytes(3)+b'\xff'*3+bytes(254*3))]:
    rgb32=struct.pack('>I',256<<16)+b''.join(bytes([c])*4 for c in palette)+bytes(4)
    copper=bytearray()
    for bank in range(8):
        for low in [False,True]:
            copper+=struct.pack('>HH',0x106,(bank<<13)|(0x200 if low else 0))
            for n in range(32):
                r,g,b=palette[(bank*32+n)*3:(bank*32+n)*3+3]
                v=((r&15)<<8)|((g&15)<<4)|(b&15) if low else ((r>>4)<<8)|((g>>4)<<4)|(b>>4)
                copper+=struct.pack('>HH',0x180+n*2,v)
    (R/f'build/presentation-{name}.copper').write_bytes(copper)
    (R/f'build/presentation-{name}.rgb32').write_bytes(rgb32)
(R/'build/presentation-bits.bin').write_bytes(bytes((b>>bit)&1 for b in range(256) for bit in range(7,-1,-1)))
# The captured WHDLoad-state decoder has external slave hooks. Include the clean
# original routine, relocating its software-stack references into this build.
raw=(R/'analysis/unpacked.hunk24.bin').read_bytes();start=0x884;end=0xac2
(R/'build/presentation-decoder.bin').write_bytes(raw[start:end])
meta=json.loads((R/'analysis/unpacked.json').read_text())[24]
lines=['; Clean original hunk24 decoder, avoiding captured WHDLoad hooks.','presentation_original_decoder:']
cursor=start
for group in meta['relocations']:
    assert group['target']==20
    for off in group['offsets']:
        if not start<=off<end:continue
        if off>cursor:lines.append(f"        incbin 'build/presentation-decoder.bin',{cursor-start},{off-cursor}")
        lines.append(f'        dc.l snapshot_h20+${struct.unpack_from(">I",raw,off)[0]:x}')
        cursor=off+4
if cursor<end:lines.append(f"        incbin 'build/presentation-decoder.bin',{cursor-start},{end-cursor}")
(R/'build/presentation_decoder.i').write_text('\n'.join(lines)+'\n')
