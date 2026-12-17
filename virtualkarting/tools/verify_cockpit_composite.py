"""Check assembled compositor against independent pixel decoding and clipping."""
from pathlib import Path
import struct,json,random
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1]
u,bases=load_hunks(R/'build/cockpit_composite.hunk');entry=struct.unpack('>I',u.mem_read(bases[0],4))[0]
DST=0x100000;EVEN=0x200000;ODD=0x210000;DESC=0x220000;LUT=0x230000;STACK=0x300000;STOP=0x310000
rng=random.Random(1059);background=bytes(rng.randrange(256) for _ in range(64000));guard=bytes([0x59])*256

def reference(frame,even,odd,x,y,rows,lut):
 out=bytearray(frame)
 if not 0<rows<=512:return bytes(out)
 for yy in range(rows):
  for xx in range(64):
   if not(0<=y+yy<200 and 0<=x+xx<320):continue
   byte,bit=xx//8,7-xx%8
   index=((even[yy*16+byte]>>bit)&1)|(((even[yy*16+8+byte]>>bit)&1)<<1)|(((odd[yy*16+byte]>>bit)&1)<<2)|(((odd[yy*16+8+byte]>>bit)&1)<<3)
   if index:out[(y+yy)*320+x+xx]=lut[index]
 return bytes(out)
def run(frame,even,odd,x,y,rows,lut):
 u.mem_write(DST-256,guard+frame+guard);u.mem_write(EVEN,even);u.mem_write(ODD,odd);u.mem_write(LUT,lut)
 u.mem_write(DESC,struct.pack('>IIiii',EVEN,ODD,x,y,rows))
 u.reg_write(UC_M68K_REG_SR,0x2000)
 for reg,val in [(UC_M68K_REG_A0,DESC),(UC_M68K_REG_A1,DST),(UC_M68K_REG_A2,LUT),(UC_M68K_REG_A7,STACK)]:u.reg_write(reg,val)
 u.mem_write(STACK,struct.pack('>I',STOP));u.emu_start(entry,STOP,count=2000000)
 assert u.reg_read(UC_M68K_REG_PC)==STOP
 assert bytes(u.mem_read(DST-256,256))==guard and bytes(u.mem_read(DST+64000,256))==guard
 actual=bytes(u.mem_read(DST,64000));assert actual==reference(frame,even,odd,x,y,rows,lut),(x,y,rows)
 return actual
lut=bytes([199,0]+list(range(2,16))) # transparent maps nonzero; opaque maps zero
positions=[(-70,-25),(-64,0),(-63,0),(-1,-1),(0,0),(112,178),(300,190),(319,199),(320,0),(0,200),(0,-22)]
positions += [(rng.randrange(-70,330),rng.randrange(-25,210)) for _ in range(32)]
for x,y in positions:
 even=bytes(rng.randrange(256) for _ in range(22*16));odd=bytes(rng.randrange(256) for _ in range(22*16))
 run(background,even,odd,x,y,22,lut)
for n in [0,-1,513]:run(background,bytes(16),bytes(16),0,0,n,lut)
# Build a lossless joint palette from the candidate track palette + Copper colours.
track=(R/'analysis/candidate-palette.rgb').read_bytes();colors=[]
def index(rgb):
 if rgb not in colors:colors.append(rgb)
 return colors.index(rgb)
track_map=bytes(index(track[i:i+3]) for i in range(0,768,3));track_unique=len(colors)
ram=(R/'analysis/winuae-state/CRAM.bin').read_bytes();chip=(R/'analysis/winuae-state/CHIP.bin').read_bytes();cop=struct.unpack_from('>I',chip,0x88)[0];regs={}
for p in range(cop,cop+0x2000,4):
 a,v=struct.unpack_from('>HH',ram,p)
 if (a,v)==(0xffff,0xfffe):break
 if not a&1:regs[a]=v
cockpit_map=bytearray([0])
for n in range(1,16):
 v=regs[0x1a0+n*2];cockpit_map.append(index(bytes([((v>>8)&15)*17,((v>>4)&15)*17,(v&15)*17])))
assert len(colors)<=256
pal=b''.join(colors)+bytes((256-len(colors))*3)
assert all(pal[track_map[i]*3:track_map[i]*3+3]==track[i*3:i*3+3] for i in range(256))
# Reference ground is enlarged from replayed 160x100 output; this artifact tests
# compositing only, and must not be represented as new 1x1 ground sampling.
raw=(R/'analysis/winuae-replayed-frame.buffer').read_bytes()
source_frame=bytes(raw[(99-y//2)*256+48+x//2] for y in range(200) for x in range(320))
remap=struct.unpack('>I',u.mem_read(bases[0]+4,4))[0]
u.mem_write(DST-256,guard+source_frame+guard);u.mem_write(LUT,track_map)
u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A0,DST);u.reg_write(UC_M68K_REG_A1,LUT);u.reg_write(UC_M68K_REG_A7,STACK);u.mem_write(STACK,struct.pack('>I',STOP))
u.emu_start(remap,STOP,count=1000000);assert u.reg_read(UC_M68K_REG_PC)==STOP
frame=bytes(u.mem_read(DST,64000));assert frame==bytes(track_map[v] for v in source_frame)
assert bytes(u.mem_read(DST-256,256))==guard and bytes(u.mem_read(DST+64000,256))==guard
info=json.loads((R/'analysis/winuae-cockpit.json').read_text())
for pair in (0,2):
 a,b=info['sprites'][pair:pair+2];rows=a['end']-a['y'];even=ram[a['pointer']:a['pointer']+rows*16];odd=ram[b['pointer']:b['pointer']+rows*16]
 frame=run(frame,even,odd,a['x']-128,a['y']-65,rows,bytes(cockpit_map))
(R/'build/cockpit-composited.chunky').write_bytes(frame);(R/'build/cockpit-composited.rgb').write_bytes(pal)
(R/'build/track-palette-remap.bin').write_bytes(track_map);(R/'build/cockpit-palette-remap.bin').write_bytes(cockpit_map)
(R/'analysis/cockpit-composited.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(pal[v*3:v*3+3] for v in frame))
report={'cpu':'68030','synthetic_cases':len(positions)+3,'captured_sprite_pairs':2,'pixel_oracle':'exact','buffer_guards':'unchanged','track_unique_colors':track_unique,'combined_colors':len(colors),'track_palette_remap':'lossless','artifact_ground':'2x enlarged reference, not new 1x1 ground sampling','live_animation':'not yet connected'}
(R/'analysis/cockpit-composite-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
