"""Executed scene instruction breakdown; never interpret these as CPU cycles."""
from pathlib import Path
import struct,json,hashlib,sys
from collections import Counter
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_030
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
name=sys.argv[1] if len(sys.argv)>1 else 'VK-Scene-AGA'
g=Game(name);u=g.u
code=bytes(u.mem_read(0x10000,65536));api=struct.unpack_from('>27I',code,code.index(b'VKSP')+4)
functions={api[11]:'perspective_setup',api[12]:'perspective_setup',api[14]:'ground_samples',api[15]:'ground_samples',api[16]:'sky',api[17]:'sky',api[18]:'objects',api[19]:'objects',api[20]:'affine',api[21]:'affine'}
cs=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_030)
divpcs=set()
for start in api[11:13]:
 for ins in cs.disasm(bytes(u.mem_read(start,128)),start):
  if ins.mnemonic.startswith('divs'):divpcs.add(ins.address);break
assert len(divpcs)==2
reports=[]
for track,view in [(t,0) for t in range(3)]+[(1,1)]:
 g.scene(track,1,view)
 for mode in [0,1]:
  u.mem_write(g.res[0],bytes([mode]));g.call(g.render)
  counts=Counter();calls=Counter();stack=[];active=[False];operands=[]
  def trace(u,pc,size,unused):
   if pc==api[0]:active[0]=True
   if pc==api[3]:active[0]=False
   if not active[0]:return
   while stack and pc==stack[-1][0]:stack.pop()
   if pc in functions:
    cat=functions[pc];calls[cat]+=1
    ret=struct.unpack('>I',u.mem_read(u.reg_read(UC_M68K_REG_A7),4))[0]
    stack.append((ret,cat))
   counts[stack[-1][1] if stack else 'scene_control_and_diagnostics']+=1
   if pc in divpcs:
    operands.append([u.reg_read(UC_M68K_REG_D2),u.reg_read(UC_M68K_REG_D3),u.reg_read(UC_M68K_REG_D5)])
  hook=u.hook_add(UC_HOOK_CODE,trace);u.ctl_remove_cache(0,0x1000000);g.call(g.render);u.hook_del(hook)
  assert len(operands)==calls['perspective_setup']
  row=dict(track=track,view='perspective' if view==0 else 'overhead',resolution='2x2' if mode else '1x1',instructions=dict(counts),calls=dict(calls),divides=len(operands),division_operands=operands,total_instructions=sum(counts.values()))
  reports.append(row);print({k:v for k,v in row.items() if k!='division_operands'},flush=True)
out=dict(scope=__doc__,binary_sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),cases=reports)
(R/'analysis'/('scene-instructions.json' if name=='VK-Scene-AGA' else name.lower()+'-instructions.json')).write_text(json.dumps(out,indent=2)+'\n')
