"""Linked games: three-state input, four levels, flyover, exact index wrapping."""
from pathlib import Path
import struct,json,random,hashlib
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];W=R/'work/filter-extra';reports=[];rng=random.Random(444)
for name in ['VK-Filter-AGA','VK-Filter-RTG','VK-Filter-RTG-Test-320-200','VK-Filter-RTG-Test-320-256','VK-Filter-RTG-Test-1920-1080']:
 u,bases=load_hunks(R/'build'/name,memory_size=0x4000000)
 def tag(t,n):
  found=[]
  for b in bases:
   p=bytes(u.mem_read(b,4096)).find(t)
   if p>=0:found.append(b+p)
  assert len(found)==1,(name,t);return struct.unpack('>'+str(n)+'I',u.mem_read(found[0]+4,n*4))
 on,inp,full,low,tex,fly,cached=tag(b'VKMP',7);timer,notice,target,layout,width,height,legacy,phase,handler,tabdata=tag(b'VKMT',10)
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def reg(a,v):u.reg_write(a,v&0xffffffff)
 def call(fn,args=[]):
  reg(UC_M68K_REG_SR,0x2000);reg(UC_M68K_REG_A7,0x3f00000);put(0x3f00000,0x3f10000)
  for i,v in enumerate(args):put(0x3f00004+4*i,v)
  u.emu_start(fn,0x3f10000,count=5000000);assert u.reg_read(UC_M68K_REG_PC)==0x3f10000
 def key(code):
  u.mem_write(0x3300000,struct.pack('>IBBH',0,1,0,code));reg(UC_M68K_REG_A0,0x3300000);reg(UC_M68K_REG_A1,tabdata);call(handler)
 assert u.mem_read(on,1)==b'\2'
 for code in [0x57,0x24]:
  for expected in [0,1,2]:
   key(code);assert u.mem_read(on,1)==bytes([expected]) and u.mem_read(timer,2)==b'\0d'
   key(code);assert u.mem_read(on,1)==bytes([expected]);key(code|128)
 base=bytes((i*17+i//512*13)%256 for i in range(524288));maps=bytes((i*7+i//256*3)%256 for i in range(174080));u.mem_write(0x3000000,base);u.mem_write(0x3100000,maps);put(tex,0x3100000)
 def pixel(x,y,l):
  ix=(x&0xffffffff)>>16;ix=ix-65536 if ix&32768 else ix;idx=((y&0x7fe00)+ix)&0x7ffff
  return base[idx] if not l else maps[[0,0,131072,163840,172032][l]+((idx>>(l*2))&((0x7ffff>>(l*2))&~((512>>l)-1)))+((idx>>l)&((512>>l)-1))]
 cases=0
 steps=[t+d for t in [43691,65536,87382,131072,174763,349526] for d in [-1,0,1]]+[rng.randint(-1000000,1000000) for _ in range(12)]
 for setting in [0,1,2]:
  u.mem_write(on,bytes([setting]))
  for f in [0,255]:
   u.mem_write(fly,bytes([f]))
   for sample in [1,2]:
    for sx in steps:
     sy=0;x=rng.getrandbits(32);y=rng.getrandbits(32);x0=x;y0=y
     fp=abs(sx) if cached or sample==2 else abs(sx)//2
     thresholds=[] if setting==0 else [65536,131072] if setting==1 else [43691,87382,174763,349526]
     lev=sum(fp>=t for t in thresholds);expected=bytearray([165]*672)
     if cached:
      for i in range(0,320,sample):
       v=pixel(x,y,lev);expected[i:i+sample]=bytes([v])*sample
       if sample==2:expected[336+i:336+i+sample]=bytes([v])*sample
       x=(x-sx)&0xffffffff
      u.mem_write(0x3200000,bytes([165])*672);call(cached,[0x3200000,0x3000000,0,x0,y0,sx,sy,sample,320,336])
      assert bytes(u.mem_read(0x3200000,672))==expected,(name,setting,f,sample,sx,lev)
     else:
      exp=[]
      if sample==1:x=(x-sx//2)&0xffffffff
      for i in range(320//sample):
       dx=(sx-sx//2 if i%2==0 else sx//2) if sample==1 else sx;x=(x-dx)&0xffffffff;exp.append(pixel(x,y,lev))
      for rr,v in [(UC_M68K_REG_D0,x0),(UC_M68K_REG_D1,y0),(UC_M68K_REG_D6,sy),(UC_M68K_REG_D7,sx),(UC_M68K_REG_A0,0x3200000),(UC_M68K_REG_A1,0x3000000)]:reg(rr,v)
      call(full if sample==1 else low);assert bytes(u.mem_read(0x3200000,len(exp)))==bytes(exp),(name,setting,f,sample,sx,lev)
     cases+=1
 # Notice now appears during flyover too; verify exact pixels and expiry.
 put(phase,3);u.mem_write(fly,b'\xff')
 for setting,label in [(0,'off'),(1,'on'),(2,'extra')]:
  u.mem_write(on,bytes([setting]));u.mem_write(timer,b'\0\1')
  if cached:
   put(legacy,0);put(width,854);put(height,480);put(layout+8,864);put(target,0x3200000);expected=bytearray([165])*(864*480);pix=(W/f'notice-{label}2.bin').read_bytes()
   for yy in range(18):expected[(458+yy)*864+299:(458+yy)*864+555]=pix[yy*256:(yy+1)*256]
  else:
   put(target,0x3200000);expected=bytearray([165])*64000;pix=(W/f'notice-{label}_planar.bin').read_bytes()
   for plane in range(8):
    for yy in range(9):expected[plane*8000+(187+yy)*40+12:plane*8000+(187+yy)*40+28]=pix[plane*144+yy*16:plane*144+(yy+1)*16]
  u.mem_write(0x3200000,bytes([165])*len(expected));call(notice);assert bytes(u.mem_read(0x3200000,len(expected)))==expected and u.mem_read(timer,2)==b'\0\0'
 reports.append({'build':name,'sha256':hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),'span_cases':cases,'three_state_keys':True,'flyover_filter_and_notice':True,'levels_and_boundaries':True});print('PASS',name,cases,flush=True)
(R/'analysis/filter-extra-linked-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
