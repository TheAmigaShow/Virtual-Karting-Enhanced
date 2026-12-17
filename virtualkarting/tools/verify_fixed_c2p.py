"""Both converters versus an independent bit oracle, source boundaries and traffic."""
from pathlib import Path
import struct,subprocess,random,json
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_MEM_READ
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
(R/'work/fixed-c2p.s').write_text("        section code,code\n        dc.l c2p2x2_fixed,c2p2x2_8_c5_gen,c2p2x2_8_c5_gen_init\n        include 'c2p2x2_fixed.s'\n        include 'normal/c2p2x2_8_c5_gen.s'\n")
subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-kick1hunks','-Iprototype','-Ivendor/kalms-c2p','-o','build/fixed-c2p-test','work/fixed-c2p.s'],cwd=R,check=True)
u,b=load_hunks(R/'build/fixed-c2p-test',memory_size=0x1000000);fixed,old,init=struct.unpack('>3I',u.mem_read(b[0],12))
SRC,DST=0x200000,0x300000
regs=[UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
def call(pc):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);u.mem_write(0xef0000,struct.pack('>I',0xef1000));u.emu_start(pc,0xef1000,count=1000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
for reg,value in [(UC_M68K_REG_D0,160),(UC_M68K_REG_D1,100),(UC_M68K_REG_D2,0),(UC_M68K_REG_D3,0),(UC_M68K_REG_D4,40),(UC_M68K_REG_D5,8000),(UC_M68K_REG_D6,160)]:u.reg_write(reg,value)
call(init);rng=random.Random(1059);reports=[]
for case,pixels in enumerate([bytes(16000),bytes([255])*16000,bytes(range(256))*62+bytes(range(128)),rng.randbytes(16000)]):
 expected=bytearray(64000)
 for i,p in enumerate(pixels):
  y,x=divmod(i,160)
  for plane in range(8):
   if p&(1<<plane):
    at=plane*8000+y*80+x//4;bits=3<<(6-(x%4)*2);expected[at]|=bits;expected[at+40]|=bits
 for name,fn in [('generic',old),('fixed',fixed)]:
  u.mem_write(SRC,pixels+bytes(16));u.mem_write(DST-16,b'Z'*16+bytes(64000)+b'Z'*16)
  u.reg_write(UC_M68K_REG_A0,SRC);u.reg_write(UC_M68K_REG_A1,DST);before=[u.reg_read(r) for r in regs]
  stats={'instructions':0,'source_read_bytes':0,'source_padding_read_bytes':0,'destination_read_bytes':0,'destination_write_bytes':0};seen=bytearray(64000)
  def access(uc,kind,addr,n,value,data):
   if SRC<=addr<SRC+16016:stats['source_read_bytes' if addr<SRC+16000 else 'source_padding_read_bytes']+=n
   if DST<=addr<DST+64000:
    stats['destination_read_bytes' if kind==UC_MEM_READ else 'destination_write_bytes']+=n
    if kind!=UC_MEM_READ:
     for j in range(addr-DST,addr-DST+n):seen[j]+=1
  h=u.hook_add(UC_HOOK_CODE,lambda *a:stats.__setitem__('instructions',stats['instructions']+1));m=u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,access)
  u.ctl_remove_cache(0,0x1000000);call(fn);u.hook_del(h);u.hook_del(m)
  assert bytes(u.mem_read(DST,64000))==bytes(expected),(case,name)
  assert min(seen)==max(seen)==1 and stats['destination_read_bytes']==0
  assert bytes(u.mem_read(DST-16,16))==b'Z'*16 and bytes(u.mem_read(DST+64000,16))==b'Z'*16
  assert bytes(u.mem_read(SRC,16000))==pixels and [u.reg_read(r) for r in regs]==before
  if name=='fixed':assert stats['source_padding_read_bytes']==0
  if case==0:reports.append(dict(name=name,**stats))
 print(case,'PASS',flush=True)
report=dict(cases=4,pixels_exact=True,guards=True,registers=True,traffic=reports)
(R/'analysis/fixed-c2p-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
