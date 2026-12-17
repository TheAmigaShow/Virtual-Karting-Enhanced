"""Recover and identify original presentation assets without changing a game build.

Requires project Python/Unicorn/Capstone and ImageMagick's convert command.
Offsets below are original hunk-relative addresses, not native entry points.
"""
from pathlib import Path
import hashlib,json,re,struct,subprocess
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import UC_CPU_M68K_M68030,UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_PC

R=Path(__file__).resolve().parents[1]
OUT=R/'analysis/presentation-audit';OUT.mkdir(exist_ok=True)
sha=lambda data:hashlib.sha256(data).hexdigest()
meta=json.loads((R/'analysis/unpacked.json').read_text())
main=(R/'analysis/unpacked.hunk00.bin').read_bytes()
rel={off:group['target'] for group in meta[0]['relocations'] for off in group['offsets']}
word=lambda off:struct.unpack_from('>I',main,off)[0]

# Establish dispatch from instruction bytes AND relocation targets. A linear
# listing sometimes misdecodes instructions following inline data words.
edges=[(0x364,0,0x1068),(0x37c,0,0x11f8),(0x4ac,0,0x19c2),
       (0x514,0,0x5a5a),(0x55e,0,0xdf8),(0x217a,0,0x1414)]
for at,hunk,target in edges:
    assert main[at:at+2]==b'\x4e\xf9' and rel[at+2]==hunk and word(at+2)==target
for at,target in [(0x106a,0),(0x1204,0xfe00)]:
    assert rel[at]==12 and word(at)==target
assert rel[0x1a0a]==14 and word(0x1a0a)==0
assert rel[0x1444]==14 and word(0x1444)==0x41f4
assert main[0x5a5a:0x5a60]==bytes.fromhex('50f900002c19')
assert main[0x5a60:0x5a66]==bytes.fromhex('42b900005bd8')
assert rel[0xb4ea]==18 and word(0xb4ea)==0x10
assert main[0xb6b6:0xb6bc]==bytes.fromhex('54b900005bd8')

# Execute the supplied game's own decompressor with a separate software stack.
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68030)
u.mem_map(0,0x800000)
decoder=bytearray((R/'analysis/unpacked.hunk24.bin').read_bytes())
for group in meta[24]['relocations']:
    assert group['target']==20
    for at in group['offsets']:
        struct.pack_into('>I',decoder,at,struct.unpack_from('>I',decoder,at)[0]+0x20000)
u.mem_write(0x10000,bytes(decoder))
def decode(packed):
    packed=bytearray(packed);size=struct.unpack_from('>I',packed,len(packed)-4)[0]>>8
    assert 0<size<0x100000
    struct.pack_into('>I',packed,0,len(packed))
    u.mem_write(0x100000,bytes(packed));u.mem_write(0x300000-32,b'\xa5'*(size+64))
    u.mem_write(0x20008,struct.pack('>I',0x90000));u.mem_write(0x90000,struct.pack('>I',0x80000))
    u.reg_write(UC_M68K_REG_A0,0x100000);u.reg_write(UC_M68K_REG_A1,0x300000)
    u.emu_start(0x10884,0x80000,count=100000000)
    assert u.reg_read(UC_M68K_REG_PC)==0x80000
    assert bytes(u.mem_read(0x300000-32,32))==b'\xa5'*32
    assert bytes(u.mem_read(0x300000+size,32))==b'\xa5'*32
    return bytes(u.mem_read(0x300000,size))
def ppm(name,pixels,palette,width=320,height=200):
    path=OUT/(name+'.ppm')
    path.write_bytes(f'P6\n{width} {height}\n255\n'.encode()+b''.join(palette[x*3:x*3+3] for x in pixels))
    subprocess.run(['convert',str(path),str(path.with_suffix('.png'))],check=True)
def planar_pixels(data,width=320,height=200,planes=8):
    stride=width//8;plane_bytes=stride*height
    return bytes(sum(((data[p*plane_bytes+y*stride+x//8]>>(7-x%8))&1)<<p
                     for p in range(planes)) for y in range(height) for x in range(width))
def reencode(pixels,width,height,planes):
    return bytes(sum(((pixels[y*width+x+bit]>>plane)&1)<<(7-bit) for bit in range(8))
                 for plane in range(planes) for y in range(height) for x in range(0,width,8))

report=dict(scope='original-code and asset audit; no production code changes',assets=[],
            original_hunk00_sha256=sha(main),dispatch_edges=[dict(at=hex(a),hunk=h,target=hex(t)) for a,h,t in edges])
bank=(R/'analysis/unpacked.hunk12.bin').read_bytes();assert len(bank)==2*0xfe00
for index,name in enumerate(['publisher','title']):
    data=bank[index*0xfe00:(index+1)*0xfe00]
    pixels=planar_pixels(data)
    assert reencode(pixels,320,200,8)==data[:64000]
    palette=b''.join(data[64000+j*4+1:64000+j*4+4] for j in range(256))
    ppm(name,pixels,palette)
    (OUT/(name+'.chunky')).write_bytes(pixels);(OUT/(name+'.rgb')).write_bytes(palette)
    report['assets'].append(dict(name=name,hunk=12,offset=hex(index*0xfe00),bytes=len(data),
                                sha256=sha(data),width=320,height=200,planes=8,round_trip=True))
bank=(R/'analysis/unpacked.hunk14.bin').read_bytes()
for name,start,end in [('credits',0,0x41f4),('demo-introduction',0x41f4,len(bank))]:
    packed=bank[start:end];data=decode(packed);assert len(data)==60960
    pixels=planar_pixels(data,height=1524,planes=1)
    assert reencode(pixels,320,1524,1)==data
    ppm(name,pixels,bytes(3)+b'\xff'*3,height=1524)
    (OUT/(name+'.mono')).write_bytes(data)
    report['assets'].append(dict(name=name,hunk=14,offset=hex(start),packed_bytes=len(packed),
                                packed_sha256=sha(packed),decoded_bytes=len(data),sha256=sha(data),
                                width=320,height=1524,planes=1,round_trip=True,decoder_guards=True))
ppm('options',(R/'build/menu-3.chunky').read_bytes(),(R/'build/menu-3.rgb').read_bytes())

# The files historically called "route" are the hunk-18 replay input bank.
source=(R/'original/VirtualKartingAGA/VK_DATA.bin').read_bytes()
report['replay_resources']=[]
for track,pcs in enumerate([(0x4770,0x47d2),(0x4848,0x48aa),(0x4920,0x4982)]):
    for class_index,pc in enumerate(pcs):
        assert rel[pc+2]==18 and word(pc+2)==0
        size=word(pc+12);offset=word(pc+22);data=decode(source[offset:offset+size])
        assert data==(R/f'build/session-route-{track}-{class_index}.bin').read_bytes()
        assert len(data)%2==0
        report['replay_resources'].append(dict(track=track,cc=125 if class_index==0 else 100,
              original_load_pc=hex(pc),file_offset=hex(offset),bytes=len(data),words=len(data)//2,
              sha256=sha(data),matches_prepared_resource=True))

cs=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020)
regions=[(0x328,0x66e),(0x1068,0x11a8),(0x11f8,0x1366),(0x1414,0x1528),
         (0x19c2,0x1b3a),(0x1b7c,0x1d34),(0x1e16,0x1f02),(0x1fe6,0x21d8),
         (0x2b54,0x2c0a),(0x5a5a,0x5bd6),(0xb4d8,0xb6cc)]
listing=[]
for start,end in regions:
    listing.append(f'\n; Original hunk 0: ${start:x}..${end:x}; includes compiler software-stack calls.')
    for ins in cs.disasm(main[start:end],start):
        refs=[f'H{rel[o]}+${word(o):x}' for o in range(ins.address,ins.address+ins.size) if o in rel]
        listing.append(f'{ins.address:08x}: {ins.bytes.hex():24} {ins.mnemonic:12} {ins.op_str}'+
                       (' ; '+', '.join(refs) if refs else ''))
(OUT/'original-entry-points.asm').write_text('\n'.join(listing)+'\n')
report['already_embedded_assets']=[]
snapshot_symbols=(R/'build/live_snapshot.i').read_text()
for hunk in [12,14]:
    match=re.search(rf'snapshot_h{hunk} equ (snapshot_\w+)\+\$([0-9a-f]+)',snapshot_symbols)
    label,offset=match.groups();offset=int(offset,16)
    original=(R/f'analysis/unpacked.hunk{hunk:02}.bin').read_bytes()
    stored=(R/f'build/{label}.bin').read_bytes()[offset:offset+len(original)]
    assert stored==original
    report['already_embedded_assets'].append(dict(hunk=hunk,bytes=len(original),identical=True))
report['unchanged_builds']={n:sha((R/'build'/n).read_bytes()) for n in
    ['VK-Settings-AGA','VK-Settings-RTG','VK-Settings-AGA-RTG.zip','VK-Sampler-AGA-RTG.zip']}
(OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
