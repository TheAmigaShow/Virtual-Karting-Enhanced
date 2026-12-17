"""Exercise actual preference assembly, DOS faults, file validation and UI defaults."""
from pathlib import Path
import struct,json,hashlib,itertools
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
NAMES=['PROGDIR:vk-settings.0','PROGDIR:vk-settings.1']
def pack(values,generation=1,version=1,magic=b'VKST',reserved=0):
 head=magic+struct.pack('>7I',version,generation,*values);checksum=0x9e3779b9
 for word in struct.unpack('>8I',head):checksum=(((checksum<<5)|(checksum>>27))&0xffffffff)^word
 return head+struct.pack('>2I',checksum,reserved)
reports=[]
for backend in ['AGA','RTG']:
 g=Game('VK-Settings-'+backend);u=g.u;code=bytes(u.mem_read(0x10000,65536))
 api=struct.unpack_from('>14I',code,code.index(b'VKSG')+4);init,load,save,defaults=api[:4];track,cls,view,manual,res,gen,slot,status,previous,buffer=api[4:]
 files={};handles={};messages=[];calls=[];fault=[None];DOS=0xe10000
 def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def values():return tuple(rd(a) for a in [track,cls,view,manual])+(u.mem_read(res,1)[0],)
 def setvalues(v):
  for a,x in zip([track,cls,view,manual],v):g.put(a,x)
  u.mem_write(res,bytes([v[4]]))
 def call(pc):u.reg_write(UC_M68K_REG_A6,DOS);g.call(pc)
 def cstr(a):return bytes(u.mem_read(a,100)).split(b'\0')[0].decode()
 def stub(u,pc,size,data):
  off=pc-DOS;d1,d2,d3=[u.reg_read(x) for x in [UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3]];result=0;calls.append(off)
  if off==-30:
   name=cstr(d1);assert name in NAMES;assert d2 in [1005,1006]
   if d2==1006 and fault[0]=='open':pass
   elif d2==1006 or name in files:
    if d2==1006:files[name]=b''
    result=100+len(handles);handles[result]=(name,d2)
  elif off==-42:
   if fault[0]=='read':result=0xffffffff
   else:
    b=files[handles[d1][0]][:d3];u.mem_write(d2,b);result=len(b)
  elif off==-48:
   result=17 if fault[0]=='short' else (0 if fault[0]=='write' else d3)
   files[handles[d1][0]]=bytes(u.mem_read(d2,result))
  elif off==-36:
   name,how=handles.pop(d1);result=0 if fault[0]=='close' and how==1006 else 1
  elif off==-948:messages.append(cstr(d1))
  else:raise AssertionError(off)
  u.reg_write(UC_M68K_REG_D0,result)
  sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
 u.hook_add(UC_HOOK_CODE,stub,begin=DOS-1000,end=DOS)
 record_before=bytes(u.mem_read(g.main+0x3668,72))
 call(load);assert values()==(1,1,0,0,0) and rd(gen)==0
 call(save);assert not files # Do not create/rewrite files when nothing changed.
 # All 48 supported preference combinations and shared AGA/RTG file encoding.
 combinations=list(itertools.product(range(3),range(2),range(2),range(2),range(2)))
 for v in combinations:
  call(init);files.clear();files[NAMES[0]]=pack(v,5);call(load)
  assert values()==v and rd(gen)==5 and rd(slot)==0 and not handles
  before=dict(files);call(save);assert files==before and rd(gen)==5
 # Normal generation selection, save alternating slots, reload and reset defaults.
 call(init);files.clear();setvalues((2,0,1,1,1));call(save);assert files[NAMES[0]]==pack((2,0,1,1,1))
 call(init);call(load);assert values()==(2,0,1,1,1)
 setvalues((0,1,0,1,0));call(save);assert files[NAMES[1]]==pack((0,1,0,1,0),2)
 call(init);call(load);assert values()==(0,1,0,1,0) and rd(gen)==2
 call(defaults);call(save);assert files[NAMES[0]]==pack((1,1,0,0,0),3)
 call(init);call(load);assert values()==(1,1,0,0,0) and rd(gen)==3
 # Corrupt newest slot; keep all fields from the older valid slot atomically.
 valid=pack((2,0,1,1,1),9);bad=[]
 good=pack((0,1,0,0,0),10)
 bad.extend(good[:n] for n in [0,1,8,12,31,39]);bad.extend([good+b'\0',good+b'X'*100,bytes([good[0]^1])+good[1:]])
 bad.extend([pack((0,1,0,0,0),10,2),pack((0,1,0,0,0),0),pack((0,1,0,0,0),10,reserved=1)])
 b=bytearray(good);b[32]^=1;bad.append(bytes(b))
 for i in range(5):
  for wrong in [3 if i==0 else 2,0xffffffff]:
   v=[0,1,0,0,0];v[i]=wrong;bad.append(pack(v,10))
 for broken in bad:
  files.clear();files.update({NAMES[0]:valid,NAMES[1]:broken});call(init);call(load)
  assert values()==(2,0,1,1,1) and rd(gen)==9 and rd(slot)==0 and not handles
  files.pop(NAMES[0]);call(init);call(load);assert values()==(1,1,0,0,0) and rd(gen)==0
 # Save errors leave the previous valid slot and in-memory committed state intact.
 for f in ['open','short','write','close']:
  files.clear();files[NAMES[0]]=valid;call(init);call(load);setvalues((0,1,1,0,0));fault[0]=f;call(save);fault[0]=None
  assert files[NAMES[0]]==valid and rd(gen)==9 and rd(slot)==0 and rd(status)==0xffffffff and not handles
  call(save);assert rd(gen)==10 and files[NAMES[1]]==pack((0,1,1,0,0),10)
 # Read errors, generation wrap and invalid in-memory values are safe.
 files.clear();files[NAMES[0]]=valid;call(init);fault[0]='read';call(load);fault[0]=None;assert values()==(1,1,0,0,0)
 files[NAMES[0]]=pack((2,0,1,1,1),0xffffffff);call(init);call(load);before=dict(files);setvalues((0,0,0,0,0));call(save);assert files==before and rd(status)==0xffffffff
 call(init);g.put(track,3);before=dict(files);call(save);assert files==before
 # Execute the real options-screen R path and verify no file operations in rendering.
 call(init);setvalues((2,0,1,1,1));g.put(g.phase,5);u.mem_write(g.event,b'\x13');before=len(calls);g.call(g.render)
 assert values()==(1,1,0,0,0) and len(calls)==before
 assert bytes(u.mem_read(g.main+0x3668,72))==record_before
 # Entry points preserve caller registers, including the DOS base.
 regs=[UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
 for fn in [init,load,save]:
  for i,reg in enumerate(regs):u.reg_write(reg,DOS if reg==UC_M68K_REG_A6 else 0x123400+i)
  before=[u.reg_read(reg) for reg in regs];g.call(fn);assert before==[u.reg_read(reg) for reg in regs]
 report=dict(backend=backend,sha256=hashlib.sha256((R/'build'/('VK-Settings-'+backend)).read_bytes()).hexdigest(),combinations=len(combinations),invalid_file_cases=len(bad),alternating_slots=True,corrupt_newest_fallback=True,all_invalid_defaults=True,write_failures=True,read_failures=True,generation_wrap=True,records_untouched=True,options_reset=True,no_file_io_in_render=True,registers=True)
 reports.append(report);print(report,flush=True)
(R/'analysis/settings-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
