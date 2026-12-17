"""Verify recovered scaler against actual descriptors/assets from a race capture.
This validates drawing primitives, not active gameplay or frame presentation.
"""
from pathlib import Path
import struct,json
from cpu_hunks import load_hunks
from unicorn import *
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1]
mem=(R/'emulation/runtime/race-memory.bin').read_bytes()
base=json.loads((R/'analysis/runtime-main-base.json').read_text())['main_base']
report=json.loads((R/'analysis/race-frame-trace.json').read_text())
port,bases=load_hunks(R/'build/scaler1x1.hunk');legacy,full=struct.unpack('>II',port.mem_read(bases[0],8))
original=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);original.ctl_set_cpu_model(UC_CPU_M68K_M68030);original.mem_map(0,0x1000000);original.mem_write(0,mem)
DEST=0x180000;STATE=0x130000;STACK=0x120000;STOP=0x110000;GUARD=512
blank=bytes([0xa5])*65024

def run(u,entry,p,old=False):
 u.mem_write(DEST-GUARD,blank);u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK);u.mem_write(STACK,struct.pack('>I',STOP))
 if old:
  u.mem_write(base+0x12664,p);u.mem_write(base+0x7146,struct.pack('>I',DEST));end=base+0x12650
 else:
  u.mem_write(STATE,p);u.reg_write(UC_M68K_REG_A0,STATE);u.reg_write(UC_M68K_REG_A1,DEST);end=STOP
 u.emu_start(entry,end,count=3000000)
 assert u.reg_read(UC_M68K_REG_PC)==end
 return bytes(u.mem_read(DEST-GUARD,len(blank)))

def oracle(p,scale):
 v=struct.unpack('>19i',p[:76]);src=v[0];cx,cy,cw,ch,ax,ay,ox,oy=v[2:10];w,h=v[12:14];sw,sh=v[16:18];key=v[18]&255
 transparent,transpose,flipx,flipy=p[76:80]
 cx,cy,cw,ch,ax,ay,ox,oy,w,h=[n*scale for n in (cx,cy,cw,ch,ax,ay,ox,oy,w,h)]
 out=bytearray(blank);pitch=256 if scale==1 else 320;pad=48 if scale==1 else 0
 if not (0<w<=1024*scale and 0<h<=1024*scale):return bytes(out)
 nx,ny=(h,w) if transpose else (w,h)
 sx=min(65535,(65536+nx//2)//nx)*sw;sy=min(65535,(65536+ny//2)//ny)*sh
 for y in range(max(cy,ay+oy),min(cy+ch,ay+oy+h)):
  for x in range(max(cx,ax+ox),min(cx+cw,ax+ox+w)):
   dx,dy=x-ax-ox,y-ay-oy
   ix,iy=(dy,dx) if transpose else (dx,dy)
   fx,fy=ix*sx,iy*sy
   if flipx:fx=sw*65536-1-fx
   if flipy:fy=sh*65536-1-fy
   pixel=mem[src+(fy>>16)*sw+(fx>>16)]
   if not transparent or pixel!=key:out[GUARD+pad+y*pitch+x]=pixel
 return bytes(out)

cases=visible=0;images=set()
for entry in report['sprites']:
 p=bytes.fromhex(entry['state']);src=struct.unpack_from('>I',p)[0];sw,sh=struct.unpack_from('>II',p,64)
 port.mem_write(src,mem[src:src+sw*sh]);images.add(src)
 # Exact captured state plus a centred instance to exercise offscreen assets.
 centered=bytearray(p)
 for off,value in [(24,40),(28,30),(32,0),(36,0)]:struct.pack_into('>i',centered,off,value)
 for params in (p,bytes(centered)):
  a=run(original,base+0x123ac,params,True);b=run(port,legacy,params)
  assert a==b==oracle(params,1)
  high=run(port,full,params)
  assert high==oracle(params,2)
  assert high[:GUARD]==blank[:GUARD] and high[-GUARD:]==blank[-GUARD:]
  cases+=1;visible+=sum(x!=0xa5 for x in high)>0
result={'captured_calls':len(report['sprites']),'unique_source_images':len(images),'cases':cases,'visible_cases':visible,'original_and_legacy':'exact','full_resolution_oracle':'exact','guards':'unchanged'}
(R/'analysis/race-scaler-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
