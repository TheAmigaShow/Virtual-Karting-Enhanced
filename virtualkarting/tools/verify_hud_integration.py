"""Check assembled HUD + cockpit composition against raw sprite-bit oracle."""
from pathlib import Path
import struct,json,subprocess
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];u,b=load_hunks(R/'build/hud_composite.hunk');hud=struct.unpack('>I',u.mem_read(b[0],4))[0]
v,vb=load_hunks(R/'build/cockpit_composite.hunk');u.mem_write(0x80000,bytes(v.mem_read(vb[0],4096)));cockpit=struct.unpack('>I',v.mem_read(vb[0],4))[0]-vb[0]+0x80000
ASSET=0x100000;DST=0x200000;HEAD=0x230000;HLUT=0x231000;CLUT=0x232000;DESC=0x233000;STACK=0x300000;STOP=0x310000
assets=(R/'build/integration-assets.bin').read_bytes();heads=struct.unpack('>8I',(R/'build/integration-heads.bin').read_bytes());hlut=(R/'build/integration-hud-lut.bin').read_bytes();clut=(R/'build/integration-cockpit-lut.bin').read_bytes();background=(R/'build/integration-background.bin').read_bytes();frames=(R/'build/integration-frames.bin').read_bytes();palette=(R/'build/integration-palette.rgb').read_bytes()
u.mem_write(ASSET,assets);u.mem_write(HEAD,struct.pack('>8I',*(ASSET+p for p in heads)));u.mem_write(HLUT,hlut);u.mem_write(CLUT,clut)
def call(pc,a0,a1,a2):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK);u.mem_write(STACK,struct.pack('>I',STOP))
 for reg,value in [(UC_M68K_REG_A0,a0),(UC_M68K_REG_A1,a1),(UC_M68K_REG_A2,a2)]:u.reg_write(reg,value)
 u.emu_start(pc,STOP,count=3000000);assert u.reg_read(UC_M68K_REG_PC)==STOP

def draw(out,even,odd,x,y,rows,lut):
 for row in range(rows):
  for col in range(64):
   if not(0<=x+col<320 and 0<=y+row<200):continue
   by,bit=col//8,7-col%8
   value=((assets[even+row*16+by]>>bit)&1)|(((assets[even+row*16+8+by]>>bit)&1)<<1)
   if odd is not None:value|=((assets[odd+row*16+by]>>bit)&1)<<2|((assets[odd+row*16+8+by]>>bit)&1)<<3
   if value:out[(y+row)*320+x+col]=lut[value]
expected=bytearray(background);segments=0
for channel in range(7,-1,-1):
 p=heads[channel]
 for _ in range(64):
  pos,ctl=struct.unpack_from('>H',assets,p)[0],struct.unpack_from('>H',assets,p+8)[0]
  y=(pos>>8)|((ctl&4)<<6);end=(ctl>>8)|((ctl&2)<<7);x=((pos&255)<<1)|(ctl&1)
  if end<=y:break
  assert not ctl&128,'Unexpected attached HUD segment'
  draw(expected,p+16,None,x-128,y-65,end-y,hlut[channel*16:channel*16+16]);segments+=1;p+=(end-y+1)*16
u.mem_write(DST-256,bytes([0xa5])*256+background+bytes([0xa5])*256);call(hud,HEAD,DST,HLUT)
assert bytes(u.mem_read(DST,64000))==expected
hudframe=bytes(expected);(R/'build/integration-hud-reference.bin').write_bytes(hudframe)
capture=R/'emulation/runtime/VK-Display-Integration-15.png'
captured=subprocess.check_output(['convert',str(capture),'-crop','640x400+192+128','+repage','-filter','point','-resize','320x200!','-depth','8','rgb:-']) if capture.exists() else None
matched=[]
for frame in range(len(frames)//60):
 u.mem_write(DST,hudframe);out=bytearray(hudframe)
 for pair in range(3):
  a,b,x,y,rows=struct.unpack_from('>IIiii',frames,frame*60+pair*20)
  if rows:
   draw(out,a,b,x,y,rows,clut)
   u.mem_write(DESC,struct.pack('>IIiii',ASSET+a,ASSET+b,x,y,rows));call(cockpit,DESC,DST,CLUT)
 assert bytes(u.mem_read(DST,64000))==out,frame
 assert bytes(u.mem_read(DST-256,256))==bytes([0xa5])*256 and bytes(u.mem_read(DST+64000,256))==bytes([0xa5])*256
 if captured is not None and b''.join(palette[v*3:v*3+3] for v in out)==captured:
  matched.append(frame)
  (R/'analysis/integration-matched-15.ppm').write_bytes(b'P6\n320 200\n255\n'+captured)
 if frame in [0,35,71,107,143]:
  (R/f'analysis/integration-frame-{frame:03}.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(palette[v*3:v*3+3] for v in out))
  (R/f'build/integration-frame-{frame:03}.chunky').write_bytes(out)
report={'matching_capture_frames':matched,'hud_segments':segments,'frames':len(frames)//60,'pixel_oracle':'exact','guard_bytes':'unchanged','palette_colors':150,'hud_scope':'all non-attached lists in user capture; attached HUD lists rejected'}
(R/'analysis/hud-integration-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
