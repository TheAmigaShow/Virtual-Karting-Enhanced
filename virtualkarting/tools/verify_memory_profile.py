"""Audit uses read-only Exec queries and preserves its caller registers."""
import struct,json,hashlib
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
reports=[]
for mode in ['AGA','RTG']:
 g=Game('VK-Sampler-'+mode);u=g.u;code=bytes(u.mem_read(0x10000,65536));collect,data=struct.unpack_from('>2I',code,code.index(b'VKMA')+4)
 g.scene(1,1,0);g.call(g.render);g.put(4,0xe10000);calls=[]
 def query(u,pc,size,unused):
  if pc==0xe10000-648:
   assert u.reg_read(UC_M68K_REG_D0)==u.reg_read(UC_M68K_REG_D1)==0
   u.reg_write(UC_M68K_REG_D0,0x80008000);calls.append(('cache',0))
  else:
   addr=u.reg_read(UC_M68K_REG_A1);u.reg_write(UC_M68K_REG_D0,4);calls.append(('type',addr))
  sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,struct.unpack('>I',u.mem_read(sp,4))[0]);u.reg_write(UC_M68K_REG_A7,sp+4)
 for offset in [648,534]:u.hook_add(UC_HOOK_CODE,query,begin=0xe10000-offset,end=0xe10000-offset)
 regs=[UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
 for i,reg in enumerate(regs):u.reg_write(reg,0x123400+i)
 before=[u.reg_read(reg) for reg in regs];g.call(collect);assert before==[u.reg_read(reg) for reg in regs]
 version,n,flags=struct.unpack('>3I',u.mem_read(data+4,12));assert version==1 and flags==0x80008000
 expected=[('cache',0)]
 for i in range(n):
  ident,addr,size,first,last=struct.unpack('>5I',u.mem_read(data+16+20*i,20));assert addr and size and first==last==4
  expected.extend([('type',addr),('type',addr+size-1)])
 assert calls==expected
 reports.append(dict(backend=mode,sha256=hashlib.sha256((R/'build'/('VK-Sampler-'+mode)).read_bytes()).hexdigest(),entries=n,read_only_cache_query=True,correct_memory_ranges=True,registers_preserved=True))
(R/'analysis/memory-profile-verification.json').write_text(json.dumps(reports,indent=2)+'\n');print(reports)
