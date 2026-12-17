"""Explore portable snapshot rebasing; never writes the original game."""
import json,struct,collections,sys
from pathlib import Path
from unicorn import *
from unicorn.m68k_const import *
import trace_winuae_frame as g
R=g.R
meta=json.loads((R/'analysis/unpacked.json').read_text())
ranges=[(0x2008,0xd6190,0x400000),(g.base,0x10000000,0x600000)]
def relocate(v):
 for a,b,c in ranges:
  if a<=v<b:return v-a+c
 return v
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68030)
u.mem_map(0x300000,0x10000);u.mem_map(0x400000,0x100000);u.mem_map(0x600000,0x200000);u.mem_map(0xdff000,0x1000);u.mem_map(0xbf0000,0x10000)
for a,b,c in ranges:u.mem_write(c,bytes(g.u.mem_read(a,b-a)))
patches={}
for n,old in g.bases.items():
 for group in meta[n]['relocations']:
  for off in group['offsets']:
   p=relocate(old)+off;value=struct.unpack('>I',u.mem_read(p,4))[0];new=relocate(value)
   if new!=value:u.mem_write(p,struct.pack('>I',new));patches[p]=value
dynamic_path=R/'analysis/snapshot-dynamic-relocations.json'
if dynamic_path.exists():
 for address in json.loads(dynamic_path.read_text()):
  p=relocate(int(address,16));value=struct.unpack('>I',u.mem_read(p,4))[0]
  u.mem_write(p,struct.pack('>I',relocate(value)))
u.mem_map(0,0x1000)
base=relocate(g.base);slot=relocate(g.bases[20])+8
u.mem_write(base+0xb8a6,b'\x4e\xf9'+struct.pack('>I',base+0xb8d6))
hardware=collections.Counter()
def audit(u,access,addr,size,value,data):hardware[(u.reg_read(UC_M68K_REG_PC),access,addr,size)]+=1
for lo,hi in [(0,0xfff),(0xbf0000,0xbfffff),(0xdff000,0xdfffff)]:u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,audit,begin=lo,end=hi)
recent=collections.deque(maxlen=20);reads=collections.deque(maxlen=100)
def code(u,pc,size,data):recent.append(pc)
def read(u,access,p,size,value,data):
 if size==4:
  v=struct.unpack('>I',u.mem_read(p,4))[0]
  if relocate(v)!=v:reads.append((p,v,u.reg_read(UC_M68K_REG_PC)))
def invalid(u,access,addr,size,value,data):
 print('FAULT',hex(addr),size,'REGS',[hex(u.reg_read(r)) for r in [UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]])
 if '--learn' in sys.argv:
  candidates=[]
  for p,v,pc in reads:
   if 0<=addr-v<0x10000:
    oldp=next((p-c+a for a,b,c in ranges if c<=p<c+b-a),None)
    if oldp is not None and struct.unpack('>I',g.u.mem_read(oldp,4))[0]==v:
     candidates.append((addr-v,oldp))
  if candidates:
   _,oldp=min(candidates)
   previous=json.loads(dynamic_path.read_text())
   if hex(oldp) not in previous:
    previous.append(hex(oldp));dynamic_path.write_text(json.dumps(previous,indent=2)+'\n')
    print('LEARNED',hex(oldp))
 return False
u.hook_add(UC_HOOK_MEM_INVALID,invalid)
if '--learn' in sys.argv:
 u.hook_add(UC_HOOK_CODE,code);u.hook_add(UC_HOOK_MEM_READ,read)
g.u.mem_map(0xbf0000,0x10000);g.u.mem_map(0xdff000,0x1000)
g.u.mem_write(g.base+0xb8a6,b'\x4e\xf9'+struct.pack('>I',g.base+0xb8d6));g.u.ctl_remove_cache(g.base+0xb8a6,g.base+0xb8d6)
g.u.hook_del(g.trace_hook_handle)
results=[]
ticks=2000 if '--long' in sys.argv else 72
for tick in range(ticks):
 phase=(tick//90)%6 if '--long' in sys.argv else tick//18
 flags=[bytes([1,0,1,0]),bytes([1,0,0,1]),bytes([0,1,0,0]),bytes(4),bytes([1,0,0,0]),bytes([1,0,1,1])][phase]
 u.mem_write(relocate(g.bases[25])+0x587,flags);u.mem_write(relocate(g.bases[25])+0x608,b'\0')
 for off in [0x87f2,0x8380,0xc410]:
  u.mem_write(slot,struct.pack('>I',0x308000));u.mem_write(0x308000,struct.pack('>I',0x300000));u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xdff1c9)
  try:u.emu_start(base+off,0x300000,count=2000000)
  except UcError as e:
   print('FAIL',hex(off),str(e),'PC',hex(u.reg_read(UC_M68K_REG_PC)))
   print('RECENT',[hex(p-base) for p in recent]);print('READS',[(hex(p),hex(v),hex(pc-base)) for p,v,pc in reads][-20:]);raise
  assert u.reg_read(UC_M68K_REG_PC)==0x300000
  g.u.mem_write(g.bases[25]+0x587,flags);g.u.mem_write(g.bases[25]+0x608,b'\0')
  g.u.mem_write(g.bases[20]+8,struct.pack('>I',0x310000));g.u.mem_write(0x310000,struct.pack('>I',0x300000));g.u.reg_write(UC_M68K_REG_SR,0x2000);g.u.reg_write(UC_M68K_REG_A7,0xdff1c9)
  g.u.emu_start(g.base+off,0x300000,count=2000000)
  assert g.u.reg_read(UC_M68K_REG_PC)==0x300000
 assert bytes(u.mem_read(base+0x8494,20))==bytes(g.u.mem_read(g.base+0x8494,20)),('camera mismatch',tick)
 p=struct.unpack('>I',u.mem_read(base+0x7146,4))[0];oldp=struct.unpack('>I',g.u.mem_read(g.base+0x7146,4))[0]
 assert bytes(u.mem_read(p,25600))==bytes(g.u.mem_read(oldp,25600)),('frame mismatch',tick)
 assert bytes(u.mem_read(relocate(0x122f0),0x2e430-0x122f0))==bytes(g.u.mem_read(0x122f0,0x2e430-0x122f0)),('HUD mismatch',tick)
 results.append(tick)
print('PASS',len(results),'relocated physics/camera/frame/HUD ticks')
(R/'analysis/snapshot-relocation-verification.json').write_text(json.dumps(dict(ticks=len(results),camera='exact',original_frame='exact',hud_assets='exact',ranges=ranges,dynamic_relocations=json.loads(dynamic_path.read_text()),static_relocation_sites=len(patches)),indent=2)+'\n')

(R/'analysis/relocated-hardware-audit.json').write_text(json.dumps([dict(pc=hex(p),access=a,address=hex(v),size=s,count=n) for (p,a,v,s),n in hardware.items()],indent=2)+'\n')
