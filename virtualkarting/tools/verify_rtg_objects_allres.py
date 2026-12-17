"""Compare supported-mode objects with the milestone, including target execution."""
from pathlib import Path
import ctypes as C,struct,json,itertools,subprocess,random
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];W=R/'work/rtg-object-allres';S=R/'milestones/2026-12-11-stronger-filter/snapshot';U=C.c_ubyte;I=C.c_int32
libs={}
for label,p in [('old',S/'prototype'),('new',W/'prototype')]:
 so=W/(label+'-host.so');subprocess.run(['cc','-O2','-shared','-fPIC',str(p/'rtg_layout.c'),'-o',str(so)],check=True);libs[label]=C.CDLL(str(so))
# Use the complete new linked game, whose imported function address is exported
# in its generated layout include, rather than a different fixture compilation.
u,bases=load_hunks(R/'build/VK-Objects-RTG',memory_size=0x4000000)
# Locate compiled C text by a long unrelocated leading byte signature.
inc=(W/'layout.i').read_text();import re
first=re.search(r'dc.b (.+)',inc)[1];sig=bytes(int(v.strip()[1:],16) for v in first.split(','))
found=[]
for b in bases:
 pos=bytes(u.mem_read(b,256)).find(sig)
 if pos>=0:found.append(b+pos)
assert len(found)==1,found
textbase=found[0];off=int(re.search(r'rtg_scene_object equ rtgc_section_\d+\+(\d+)',inc)[1]);draw=textbase+off
# Relocated BSS for the reusable table is already loaded by load_hunks.
def call(args):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3f00000)
 u.mem_write(0x3f00000,struct.pack('>'+str(len(args)+1)+'I',0x3f10000,*args))
 u.emu_start(draw,0x3f10000,count=100000000);assert u.reg_read(UC_M68K_REG_PC)==0x3f10000
rng=random.Random(459);lut=bytes((i*7)&255 for i in range(256));cl=(U*256).from_buffer_copy(lut);u.mem_write(0x2010000,lut)
reports=[]
for w,h in [(320,200),(320,240),(320,256),(640,480),(854,480),(641,481),(1280,720),(1920,1080),(1920,1200)]:
 p=(I*11)();assert libs['old'].rtg_layout_make(p,w,h);p[2]+=16;p[3]=p[2]*h
 count=target=0
 for flags in itertools.product([0,1],repeat=4):
  for left,low,size in [(-4,95,(12,9)),(70,40,(12,9)),(-60,-5,(290,120)),(400,200,(30,20))]:
   sw,sh=5,7;src=bytes(i%9 for i in range(sw*sh));cs=(U*len(src)).from_buffer_copy(src);cf=(U*4)(*flags)
   v=[0]*19;v[2:6]=[0,0,160,100];v[6:10]=[left,low,0,0];v[12:14]=size;v[16:19]=[sw,sh,3];cv=(I*19)(*v)
   for step in [1,2]:
    initial=bytes([165])*(p[3]+32);out=[]
    for label in ['old','new']:
     buf=(U*len(initial)).from_buffer_copy(initial);libs[label].rtg_scene_object(p,buf,cv,cf,cs,cl,step);out.append(bytes(buf))
    assert out[0]==out[1],(w,h,flags,left,low,step,'host parity')
    count+=1
    # All orientations at normal size on target; selected full-width/max cases.
    if size==(12,9) and left==70 or (size==(290,120) and flags in [(0,0,0,0),(1,1,1,1)] and w>=854):
     u.mem_write(0x2000000,src);u.mem_write(0x2020000,struct.pack('>19i',*v));u.mem_write(0x2021000,bytes(flags));u.mem_write(0x2022000,struct.pack('>11i',*p));u.mem_write(0x2100000,initial)
     call([0x2022000,0x2100000,0x2020000,0x2021000,0x2000000,0x2010000,step])
     assert bytes(u.mem_read(0x2100000,len(initial)))==out[0],(w,h,flags,step,'linked 68030 parity')
     target+=1
 reports.append({'width':w,'height':h,'host_cases':count,'linked_68030_cases':target,'exact_to_milestone':True,'padded_pitch_and_guards':True});print('PASS',reports[-1],flush=True)
(R/'analysis/rtg-object-allres-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
