"""Prepared HUD groups vs independent bitplane rectangles, on host and 68030."""
from pathlib import Path
import ctypes as C,struct,json,subprocess,random
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];U=C.c_ubyte;I=C.c_int32
subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-shared','-fPIC','prototype/rtg_layout.c','-o','build/rtg_hud_host.so'],cwd=R,check=True)
lib=C.CDLL(str(R/'build/rtg_hud_host.so'));u,b=load_hunks(R/'build/rtg_hud.hunk',memory_size=0x2000000)
make,layout,prepare,draw=struct.unpack('>4I',u.mem_read(b[0],16))
def call(fn,args):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x1f00000)
 u.mem_write(0x1f00000,struct.pack('>'+str(len(args)+1)+'I',0x1f10000,*[v&0xffffffff for v in args]));u.emu_start(fn,0x1f10000,count=200000000)
 assert u.reg_read(UC_M68K_REG_PC)==0x1f10000
 return u.reg_read(UC_M68K_REG_D0)
rng=random.Random(73);src=bytes(rng.randrange(256) for _ in range(8*16));lut=bytes([99,0,128,250]);u.mem_write(0x120000,src);u.mem_write(0x121000,lut)
def ceil(a,b):return -(-a//b)
reports=[]
for w,h in [(320,200),(320,240),(320,256),(854,480),(641,481),(1920,1080)]:
 hx,hy=(240,200) if w==320 and h in [200,240,256] else (h,h)
 p=(I*11)();lib.rtg_layout_make(p,w,h);cache=(I*2021)();n=lib.rtg_hud_layout(p,cache);pixels=(U*(n+32))(*([165]*(n+32)))
 lib.rtg_hud_prepare(p,cache,pixels);assert bytes(pixels[n:])==b'\xa5'*32
 call(make,[0x100000,w,h]);assert call(layout,[0x100000,0x101000])==n
 assert bytes(u.mem_read(0x101000,8084))==struct.pack('>2021i',*cache)
 u.mem_write(0x200000+n,b'\xa5'*32);call(prepare,[0x100000,0x101000,0x200000]);assert bytes(u.mem_read(0x200000,n+32))==bytes(pixels)
 # All phase/pattern caches checked against separate source-pixel boundaries.
 gcd,phases,stride,_=cache[:4]
 for ph in range(phases):
  fraction=ph*gcd+gcd-1
  for pattern in range(256):
   want=bytearray(stride)
   for s in range(4):
    value=((pattern>>(3-s))&1)|(((pattern>>(7-s))&1)<<1)
    for xx in range((fraction+s*hx)//240,(fraction+(s+1)*hx)//240):want[xx]=value
   at=(ph*256+pattern)*stride;assert bytes(pixels[at:at+stride])==want
 for ox,oy in [(-20,-4),(0,0),(1,20),(17,45),(150,90),(160,120),(177,160),(300,198)]:
  out=(U*(p[3]+32))(*([165]*(p[3]+32)))
  lib.rtg_hud_segment(p,out,cache,pixels,(U*len(src)).from_buffer_copy(src),(U*4).from_buffer_copy(lut),ox,oy,8)
  ref=bytearray([165])*(p[3]+32);rel=ox if ox<96 else ox-320 if ox>=224 else ox-160;anchor=0 if ox<96 else w if ox>=224 else w//2
  for row in range(8):
   for col in range(64):
    byte=row*16+col//8;bit=7-col%8;value=((src[byte]>>bit)&1)|(((src[byte+8]>>bit)&1)<<1)
    if not value:continue
    for y in range(max(0,ceil((oy+row)*hy,200)),min(h,ceil((oy+row+1)*hy,200))):
     for x in range(max(0,anchor+ceil((rel+col)*hx,240)),min(w,anchor+ceil((rel+col+1)*hx,240))):ref[y*p[2]+x]=lut[value]
  assert bytes(out)==ref
  u.mem_write(0x400000,bytes([165])*(p[3]+32));call(draw,[0x100000,0x400000,0x101000,0x200000,0x120000,0x121000,ox,oy,8])
  assert bytes(u.mem_read(0x400000,p[3]+32))==ref
 reports.append(dict(width=w,height=h,cache_bytes=n,phases=phases,all_patterns_exact=True,segments=8,host_and_m68030=True,guards=True))
(R/'analysis/rtg-hud-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('HUD cache: all patterns/phases, 48 clipped anchored segments, host and 68030 PASS')
