"""Differential and independent pixel tests for the recovered image scaler."""
from pathlib import Path
import json, random, struct
from unicorn import *
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
base=json.loads((R/'analysis/runtime-main-base.json').read_text())['main_base']
original=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
original.ctl_set_cpu_model(UC_CPU_M68K_M68030)
original.mem_map(0,0x1000000)
original.mem_write(0,(R/'emulation/runtime/game-memory.bin').read_bytes())
port,bases=load_hunks(R/'build/scaler1x1.hunk')
legacy,full,topdown,mapped=struct.unpack('>IIII',port.mem_read(bases[0],16))
mapping=bytes((199+i//2)%256 for i in range(256))
port.mem_write(0x135000,mapping)
DEST=0x180000; SOURCE=0x140000; STATE=0x130000; STACK=0x120000; STOP=0x110000
GUARD=512; SIZE=64000
rng=random.Random(1059)
source=bytes(rng.randrange(16) for _ in range(47*39))
for u in (original,port):u.mem_write(SOURCE,source)
blank=bytes([0xa5])*(SIZE+GUARD*2)

def state(case):
 b=bytearray(84)
 def put(off,value):struct.pack_into('>I',b,off-0x12664,value&0xffffffff)
 for off,val in {0x12664:SOURCE,0x1266c:case['cx'],0x12670:case['cy'],0x12674:case['cw'],0x12678:case['ch'],0x1267c:case['ax'],0x12680:case['ay'],0x12684:case['x'],0x12688:case['y'],0x12694:case['w'],0x12698:case['h'],0x126a4:47,0x126a8:39,0x126ac:0}.items():put(off,val)
 b[76:80]=bytes(case['flags'])
 return bytes(b)

def run(u,entry,params,is_original=False):
 u.mem_write(DEST-GUARD,blank)
 u.reg_write(UC_M68K_REG_SR,0x2000)
 u.reg_write(UC_M68K_REG_A7,STACK)
 u.mem_write(STACK,struct.pack('>I',STOP))
 if is_original:
  u.mem_write(base+0x12664,params)
  u.mem_write(base+0x7146,struct.pack('>I',DEST))
  end=base+0x12650
 else:
  u.mem_write(STATE,params)
  u.reg_write(UC_M68K_REG_A0,STATE);u.reg_write(UC_M68K_REG_A1,DEST)
  end=STOP
 u.emu_start(entry,end,count=3000000)
 assert u.reg_read(UC_M68K_REG_PC)==end,hex(u.reg_read(UC_M68K_REG_PC))
 return bytes(u.mem_read(DEST-GUARD,len(blank)))

def oracle(c,scale):
 out=bytearray(blank);pitch=256 if scale==1 else 320;padding=48 if scale==1 else 0
 trans,flipx,flipy=c['flags'][1:]
 w,h=c['w']*scale,c['h']*scale
 if not (0<w<=1024*scale and 0<h<=1024*scale):return bytes(out)
 # Transposed mode samples source X down the screen, and source Y across it.
 nx,ny=(h,w) if trans else (w,h)
 step_x=min(65535,(65536+nx//2)//nx)*47
 step_y=min(65535,(65536+ny//2)//ny)*39
 cx,cy,cw,ch=(c[k]*scale for k in ('cx','cy','cw','ch'))
 left=(c['x']+c['ax'])*scale;top=(c['y']+c['ay'])*scale
 for y in range(max(cy,top),min(cy+ch,top+h)):
  for x in range(max(cx,left),min(cx+cw,left+w)):
   ix,iy=(y-top,x-left) if trans else (x-left,y-top)
   fx,fy=ix*step_x,iy*step_y
   if flipx:fx=47*65536-1-fx
   if flipy:fy=39*65536-1-fy
   pixel=source[(fy>>16)*47+(fx>>16)]
   if not c['flags'][0] or pixel:out[GUARD+padding+y*pitch+x]=pixel
 return bytes(out)

cases=[]
for flags in range(16):
 for x,y,w,h in [(20,15,31,23),(-8,-5,41,37),(140,85,35,27),(-100,20,10,12),(0,0,1,1),(0,0,160,100),(0,0,0,10),(0,0,1025,1)]:
  cases.append(dict(cx=0,cy=0,cw=160,ch=100,ax=0,ay=0,x=x,y=y,w=w,h=h,flags=[(flags>>i)&1 for i in range(4)]))
for _ in range(192):
 cx,cy=rng.randrange(20),rng.randrange(15)
 cases.append(dict(cx=cx,cy=cy,cw=rng.randrange(1,161-cx),ch=rng.randrange(1,101-cy),ax=rng.randrange(-10,11),ay=rng.randrange(-10,11),x=rng.randrange(-50,170),y=rng.randrange(-40,110),w=rng.randrange(1,200),h=rng.randrange(1,140),flags=[rng.randrange(2) for _ in range(4)]))
for i,c in enumerate(cases):
 p=state(c)
 old=run(original,base+0x123ac,p,True)
 copied=run(port,legacy,p)
 assert old==copied,('legacy mismatch',i,c)
 for scale,actual in [(1,copied),(2,run(port,full,p))]:
  expected=oracle(c,scale)
  if actual!=expected:
   diffs=[(n-GUARD,a,b) for n,(a,b) in enumerate(zip(actual,expected)) if a!=b]
   raise AssertionError((i,scale,c,len(diffs),diffs[:10]))
 # The top-down target must equal the independently sampled image flipped
 # vertically, including pixels clipped at every edge and both source flips.
 high = oracle(c,2)
 expected_top = high[:GUARD]+b''.join(high[GUARD+y*320:GUARD+(y+1)*320] for y in range(199,-1,-1))+high[-GUARD:]
 assert run(port,topdown,p)==expected_top, ('top-down mismatch',i,c)
 port.reg_write(UC_M68K_REG_A2,0x135000)
 expected_mapped=bytes(mapping[v] if v!=0xa5 else v for v in expected_top)
 assert run(port,mapped,p)==expected_mapped, ('mapped top-down mismatch',i,c)
report={'cases':len(cases),'original_vs_relocated':'exact','legacy_oracle':'exact','full_resolution_oracle':'exact','top_down_oracle':'exact','mapped_top_down_oracle':'exact','guard_bytes':'unchanged','flags':'opaque/transparent, transpose, X/Y flips','cpu':'68030'}
(R/'analysis/scaler-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
