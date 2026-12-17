"""CPU checks for compact mip addressing, disabled parity and flyover exclusion."""
from pathlib import Path
import struct,subprocess,random,json,sys
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];W=R/'work/mipmap';P=W/'prototype'
s='''        section code,code
        dc.l vk_span1x1_fast,vk_span_low,rtg_ground_mip1,rtg_ground_mip2
        dc.l mip_enabled,mip_texture,flyover_active,mip_track_0,rtg_ground_cached,mip_edge_filter
        include 'ground_fast.s'
        include 'span_low.s'
        include 'mipmap.s'
        include 'rtg_fast320.s'
        include 'rtg_muldiv.s'
        include 'work/mipmap/edges.i'
session_input: rts
        section fixture,bss
flyover_active: ds.l 1
'''
(W/'fixture.s').write_text(s)
subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030','-DGROUND_FAST=1','-Fhunkexe','-I'+str(P),'-o',str(W/'fixture.hunk'),str(W/'fixture.s')],cwd=R,check=True)
u,b=load_hunks(W/'fixture.hunk',memory_size=0x1000000);full,low,n1,n2,on,tex,fly,mips,dispatch,edges=struct.unpack('>10I',u.mem_read(b[0],40))
base=bytes((i*17+i//512*13)%256 for i in range(0x80000));maps=bytes((i*7+i//256*3)%256 for i in range(163840))
u.mem_write(0x400000,base);u.mem_write(mips,maps)
def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
def reg(r,v):u.reg_write(r,v&0xffffffff)
def signed(x):return x-0x100000000 if x&0x80000000 else x
def pixel(x,y,l):
 ix=(x>>16);ix=ix-65536 if ix&32768 else ix
 idx=((y&0x7fe00)+ix)&0x7ffff
 return base[idx] if not l else maps[(0 if l==1 else 131072)+((idx>>(l*2))&((0x7ffff>>(l*2))&~((512>>l)-1)))+((idx>>l)&((512>>l)-1))]
def call(fn,args=[]):
 reg(UC_M68K_REG_SR,0x2000);reg(UC_M68K_REG_A7,0xf00000);put(0xf00000,0xf10000)
 for i,a in enumerate(args):put(0xf00004+i*4,a)
 u.emu_start(fn,0xf10000,count=3000000);assert u.reg_read(UC_M68K_REG_PC)==0xf10000
rng=random.Random(81);cases=0
for sample in [1,2]:
 for enabled,flyover in [(0,0),(1,0),(1,1)]:
  for j in range(60):
   x=rng.getrandbits(32);y=rng.getrandbits(32);sx=rng.randint(-0xa0000,0xa0000);sy=rng.randint(-4096,4096)
   footprint=max(abs(sx),abs(sy)*128)//(2 if sample==1 else 1)
   lev=(2 if footprint>=0x20000 else 1 if footprint>=0x10000 else 0) if enabled and not flyover else 0
   u.mem_write(on,bytes([enabled]));u.mem_write(fly,bytes([flyover]));put(tex,mips)
   for r,v in [(UC_M68K_REG_D0,x),(UC_M68K_REG_D1,y),(UC_M68K_REG_D6,sy),(UC_M68K_REG_D7,sx),(UC_M68K_REG_A0,0x600000),(UC_M68K_REG_A1,0x400000)]:reg(r,v)
   expected=[]
   if sample==1:
    hx=sx//2;hy=sy//2;x=(x-hx)&0xffffffff;y=(y-hy)&0xffffffff
    for i in range(320):
     x=(x-(sx-hx if i%2==0 else hx))&0xffffffff;y=(y-(sy-hy if i%2==0 else hy))&0xffffffff
     expected.append(pixel(x,y,lev))
   else:
    for i in range(160):x=(x-sx)&0xffffffff;y=(y-sy)&0xffffffff;expected.append(pixel(x,y,lev))
   call(full if sample==1 else low)
   assert bytes(u.mem_read(0x600000,len(expected)))==bytes(expected),(sample,enabled,flyover,j,lev)
   cases+=1
for lev,fn in [(1,n1),(2,n2)]:
 for sample in [1,2]:
  for width in [320,640,854]:
   pitch=width+16;x=rng.getrandbits(32);y=rng.getrandbits(32);sx=339787;sy=-2197
   expected=bytearray([0xa5]*(pitch*2));u.mem_write(0x600000,bytes(expected))
   for i in range(0,width,sample):
    v=pixel(x,y,lev);expected[i:i+sample]=bytes([v])*sample
    if sample==2:expected[pitch+i:pitch+i+sample]=bytes([v])*sample
    x=(x-sx)&0xffffffff;y=(y-sy)&0xffffffff
   x0=(x+(width//sample)*sx)&0xffffffff;y0=(y+(width//sample)*sy)&0xffffffff
   call(fn,[0x600000,mips+(131072 if lev==2 else 0),0,x0,y0,sx,sy,sample,width,pitch])
   assert bytes(u.mem_read(0x600000,pitch*2))==bytes(expected),(lev,sample,width)
   cases+=1
for enabled,flyover in [(0,0),(1,0),(1,1)]:
 for sample in [1,2]:
  for sx,sy in [(1200,6),(-140000,201),(470000,-3120)]:
   u.mem_write(on,bytes([enabled]));u.mem_write(fly,bytes([flyover]));put(tex,mips)
   footprint=max(abs(sx),abs(sy)*128);lev=(2 if footprint>=0x20000 else 1 if footprint>=0x10000 else 0) if enabled and not flyover else 0
   x0=rng.getrandbits(32);y0=rng.getrandbits(32);x=x0;y=y0;expected=bytearray([0xa5]*672)
   u.mem_write(0x600000,bytes(expected))
   for i in range(0,320,sample):
    v=pixel(x,y,lev);expected[i:i+sample]=bytes([v])*sample
    if sample==2:expected[336+i:336+i+sample]=bytes([v])*sample
    x=(x-sx)&0xffffffff;y=(y-sy)&0xffffffff
   call(dispatch,[0x600000,0x400000,0,x0,y0,sx,sy,sample,320,336])
   assert bytes(u.mem_read(0x600000,672))==expected,(enabled,flyover,sample,lev)
   cases+=1
# Target-CPU scalar fallback for odd-sized 2x2 output.
trig=struct.unpack('>4096i',(R/'build/race-trig.bin').read_bytes()[:16384]);u.mem_write(0x710000,struct.pack('>4096i',*trig))
def si(v):return (v+2**31)%2**32-2**31
def dv(a,b):return abs(a)//abs(b)*(-1 if (a<0)!=(b<0) else 1)
for width,height,numerator in [(321,241,14000),(320,241,14000),(320,241,1000000)]:
 pitch=(width+15)&~15;expected=bytearray([165])*(pitch*height+32);u.mem_write(0x600000,bytes(expected));cam=[0,145336381,493222162,numerator,277]
 u.mem_write(0x700000,struct.pack('>11I',width,height,pitch,pitch*height,*([0]*7)));u.mem_write(0x700100,struct.pack('>5i',*cam));put(tex,mips)
 for y in range(0,height,2):
  if width%2==0 and y+1<height:continue
  den=101*height-200*y
  if den>=0:continue
  q=dv(numerator*2*height,den);xs=si(trig[1301]*q)>>4;ys=si(trig[277]*q)>>11;sx=dv(xs*120,height);sy=dv(ys*120,height)
  ax=-(si(trig[2325]*q-cam[1]-0x10000000)>>4)-xs*81+(width//2)*sx;ay=(si(trig[3349]*q-cam[2]+0x20100000)>>11)-ys*81+(width//2)*sy;sx*=2;sy*=2
  fp=max(abs(sx),abs(sy)*128);lev=2 if fp>=0x20000 else 1 if fp>=0x10000 else 0
  if not lev:continue
  for x in range(0,width,2):
   value=pixel(ax&0xffffffff,ay&0xffffffff,lev)
   for yy in range(y,min(y+2,height)):expected[yy*pitch+x:yy*pitch+min(x+2,width)]=bytes([value])*min(2,width-x)
   ax-=sx;ay-=sy
 call(edges,[0x700000,0x600000,0x700100,0x710000,0,0,0,0,0,0,2])
 assert bytes(u.mem_read(0x600000,len(expected)))==expected,(width,height,numerator)
 cases+=1
report={'cpu_cases':cases,'disabled_matches_original_sampling':True,'flyover_excluded':True,'full_precision_wrapping':True,'native_padded_pitch':True}
(R/'analysis/mipmap-cpu-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
# Exercise the actual generated input handler, including key repeat/release.
s=(P/'preview_input.s').read_text().split('session_input:\n',1)[1].rsplit('        endif',1)[0]
(W/'input-test.s').write_text('''        section code,code
        dc.l session_input,mip_enabled,resolution_requested,session_key_held,session_event
session_input:
'''+s+'''
        section data,data
mip_enabled: dc.b 1
resolution_requested: dc.b 0
session_key_held: ds.b 128
session_event: dc.b 0
        even
mip_notice_frames: dc.w 0
''')
subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030','-Fhunkexe','-o',str(W/'input-test.hunk'),str(W/'input-test.s')],cwd=R,check=True)
u,b=load_hunks(W/'input-test.hunk',memory_size=0x1000000);fn,on,res,held,event=struct.unpack('>5I',u.mem_read(b[0],20))
def key(k):
 u.mem_write(0x600000,struct.pack('>IBBH',0,1,0,k));reg(UC_M68K_REG_A0,0x600000);call(fn)
key(0x57);assert u.mem_read(on,1)==b'\0'
key(0x57);assert u.mem_read(on,1)==b'\0'
key(0xd7);key(0x57);assert u.mem_read(on,1)==b'\1'
key(2);assert u.mem_read(res,1)==b'\1'
key(1);assert u.mem_read(res,1)==b'\0'
report['F8_edge_toggle_and_sampling_keys']=True
(R/'analysis/mipmap-cpu-verification.json').write_text(json.dumps(report,indent=2)+'\n');print('F8 edge toggle and 1/2 sampling keys PASS')
