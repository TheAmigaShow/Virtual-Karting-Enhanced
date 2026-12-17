from pathlib import Path
import struct,json
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
u,b=load_hunks(R/'build/rtg_layout.hunk');make,maps,art,horizon=struct.unpack('>4I',u.mem_read(b[0],16))
def call(fn,args):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3e0000)
 u.mem_write(0x3e0000,struct.pack('>'+str(len(args)+1)+'I',0x3f0000,*args))
 u.emu_start(fn,0x3f0000,count=20000000);assert u.reg_read(UC_M68K_REG_PC)==0x3f0000
 return u.reg_read(UC_M68K_REG_D0)
report=[]
for w,h in [(320,240),(640,480),(854,480),(1280,720),(1920,1080)]:
 assert call(make,[0x100000,w,h])==1
 v=struct.unpack('>8I3i',u.mem_read(0x100000,44))
 assert v[:4]==(w,h,(w+15)&~15,((w+15)&~15)*h)
 assert v[4:8]==((w-h*4//3)//2,0,h*4//3,h)
 call(maps,[0x100000,0x101000,0x104000,0x107000,0x108000])
 xs=struct.unpack('>'+str(v[6])+'I',u.mem_read(0x101000,v[6]*4))
 ys=struct.unpack('>'+str(h)+'I',u.mem_read(0x104000,h*4))
 assert xs==tuple(x*320//v[6] for x in range(v[6]))
 assert ys==tuple(y*200//h*320 for y in range(h))
 assert call(horizon,[0x100000,100])==h//2
 report.append(dict(width=w,height=h,geometry=True,maps=True,horizon=True))
(R/'analysis/rtg-layout-68030-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('68030 layout and startup maps PASS (5 resolutions)')
