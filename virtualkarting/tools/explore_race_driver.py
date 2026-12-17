"""Development driver: original AI path supplies targets; only keys move player."""
import sys,struct,math,re,json,time
from pathlib import Path
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
t=int(sys.argv[1]) if len(sys.argv)>1 else 0;c=int(sys.argv[2]) if len(sys.argv)>2 else 1
u,b=load_hunks(R/'build/VK-Music-AGA',memory_size=0x1000000)
u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
code=bytes(u.mem_read(b[0],65536))
def api(tag,n):return struct.unpack_from(f'>{n}I',code,code.index(tag)+4)
setup,render,keys,dst,frame,trace,due=api(b'VKAP',7)
reset,main,h16,heads=api(b'VKFR',4)
phase,track,cls,event,load,prepare,palette=api(b'VKSE',7)
choice,mode,view,manual,option,seed=api(b'VKMN',6)
def rd(a):return struct.unpack('>i',u.mem_read(a,4))[0]
def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
def call(pc):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
 u.emu_start(pc,0xef1000,count=10000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000,hex(u.reg_read(UC_M68K_REG_PC)-main)
rc=bytes(u.mem_read(render,100));m=re.search(b'\x41\xf9....\x61\x00..\x51\xcf',rc,re.S);assert m
ctx=struct.unpack_from('>I',rc,m.start()+2)[0];tick=render+m.start()+8+struct.unpack_from('>h',rc,m.start()+8)[0]
call(setup);put(track,t);put(cls,c);call(load);call(reset);put(phase,3)
# Decode one complete original opponent route, hunk16+$17c format.
b=(R/f'build/session-ai-{t}-{1-c}.bin').read_bytes();o=40+struct.unpack_from('>I',b)[0];n=struct.unpack_from('>I',b,20)[0]
x,y,a=struct.unpack_from('>3i',b,o);p=o+14;pts=[(x/2**20,y/2**20)]
s=lambda x,n:(x+(1<<(n-1)))%(1<<n)-(1<<(n-1))
while p<o+n:
 v=struct.unpack_from('>H',b,p)[0];p+=4;x+=s(v>>11,5)*2**18;y+=s(v>>6,5)*2**18;pts.append((x/2**20,y/2**20))
lastlap=-99;hist=[];inputs=[];near=None
for k in range(18000):
 x=rd(main+0x8358)/2**20;y=rd(main+0x835c)/2**20;a=(rd(main+0x8350)/65536)%1024
 candidates=range(len(pts)) if near is None or t==0 else [(near+j)%len(pts) for j in range(-12,25)]
 near=min(candidates,key=lambda i:(pts[i][0]-x)**2+(pts[i][1]-y)**2)
 goal=near;length=0
 while length<(35 if t==0 else 30):
  nxt=(goal+1)%len(pts);length+=math.dist(pts[goal],pts[nxt]);goal=nxt
 dx,dy=pts[goal][0]-x,pts[goal][1]-y
 err=(math.atan2(dx,dy)*1024/(2*math.pi)-a+512)%1024-512
 # Anticipate the existing steering accumulator returning to center.
 steering=rd(main+0x941c);e=err-steering*.16
 speed=rd(main+0x943c)
 limit=6700 if t==0 else max(2500, min(6700, 250000/max(1,abs(err))))
 flags=[255 if speed<limit else 0,255 if speed>limit+250 else 0,255 if e<-3 else 0,255 if e>3 else 0]
 u.mem_write(rd(ctx+12),bytes(flags));inputs.append(flags)
 u.reg_write(UC_M68K_REG_A0,ctx);call(tick)
 lap=rd(main+0x75f0)
 if k%100==0 or lap!=lastlap:
  put(due,0);call(render)
  row=dict(tick=k,lap=lap,phase=rd(phase),pos=[round(x,2),round(y,2)],angle=round(a),error=round(err),speed=rd(main+0x943c),near=near,distance=round(math.dist((x,y),pts[near]),2),lastlap=rd(main+0x7600),time=rd(main+0x7608))
  hist.append(row);print(row,flush=True)
 lastlap=lap
 if rd(phase)==4:break
(R/f'analysis/driver-experiment-{t}-{c}.json').write_text(json.dumps(hist,indent=2))
(R/f'analysis/driver-input-{t}-{c}.bin').write_bytes(b''.join(bytes(x) for x in inputs))
