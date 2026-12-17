from pathlib import Path
import ctypes as C,struct,json,subprocess
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];U=C.c_ubyte;I=C.c_uint32
subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-shared','-fPIC','prototype/rtg_layout.c','-o','build/rtg_art_palette_host.so'],cwd=R,check=True)
lib=C.CDLL(str(R/'build/rtg_art_palette_host.so'));u,b=load_hunks(R/'build/rtg_art_palette.hunk',memory_size=0x1000000)
make,maps,policyfn,draw=struct.unpack('>4I',u.mem_read(b[0],16))
def call(fn,args):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xf00000)
 u.mem_write(0xf00000,struct.pack('>'+str(len(args)+1)+'I',0xf10000,*args));u.emu_start(fn,0xf10000,count=150000000);assert u.reg_read(UC_M68K_REG_PC)==0xf10000
 return u.reg_read(UC_M68K_REG_D0)
p=(I*11)();lib.rtg_layout_make(p,854,480);x=(I*640)();y=(I*480)();xb=(I*321)();yb=(I*201)();lib.rtg_layout_maps(p,x,y,xb,yb)
call(make,[0x100000,854,480]);call(maps,[0x100000,0x102000,0x104000,0x106000,0x108000])
reports=[]
for case in ['existing_black','unused_pen','all_used']:
 pal=[0x1000000]+[(1+(i*37)%255)*0x01010101 for i in range(768)]+[0]
 if case=='existing_black':pal[1+42*3:4+42*3]=[0]*3
 src=bytes(i%(255 if case=='unused_pen' else 256) for i in range(64000))
 original=(I*770)(*pal);prepared=(I*770)();source=(U*64000).from_buffer_copy(src)
 policy=lib.rtg_art_palette(original,prepared,source);black=policy&255
 assert prepared[1+black*3:4+black*3]==[0,0,0]
 assert list(original)==pal
 assert bool(policy&0x10000)==(case=='all_used')
 u.mem_write(0x110000,struct.pack('>770I',*pal));u.mem_write(0x120000,src)
 assert call(policyfn,[0x110000,0x111000,0x120000])==policy
 assert bytes(u.mem_read(0x111000,3080))==struct.pack('>770I',*prepared)
 out=(U*(p[3]+32))(*([165]*(p[3]+32)));lib.rtg_art_prepare_palette(p,out,source,x,y,policy)
 for row in range(480):
  for col in range(p[2]):
   want=black
   if p[4]<=col<p[4]+p[6]:
    want=src[y[row]+x[col-p[4]]]
    if policy&0x10000 and want==255:want=(policy>>8)&255
   assert out[row*p[2]+col]==want
 assert bytes(out[p[3]:])==b'\xa5'*32
 u.mem_write(0x300000,bytes([165])*(p[3]+32));call(draw,[0x100000,0x300000,0x120000,0x102000,0x104000,policy])
 assert bytes(u.mem_read(0x300000,p[3]+32))==bytes(out)
 reports.append(dict(case=case,black_pen=black,remap=bool(policy&0x10000),host_and_m68030_exact=True,guards=True))
(R/'analysis/rtg-art-palette-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('True-black borders, unused/existing pens and full-palette remap: host and 68030 PASS')
