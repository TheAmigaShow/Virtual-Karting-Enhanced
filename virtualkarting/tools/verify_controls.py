"""Execute standard-port decoding, input mixing and OS ownership cleanup."""
import hashlib,json,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for backend in ['AGA','RTG']:
 binary=R/f'build/VK-Controls-{backend}';u,b=load_hunks(binary,memory_size=0x1000000)
 code=bytes(u.mem_read(b[0],65536))
 def api(tag,n):return struct.unpack_from(f'>{n}I',code,code.index(tag)+4)
 op,cl,update,mapping,poll,keys,raw,backendp,status,polls,events,history,io,owned,second,potbase,handler,keyhandler,kbd,tab=api(b'VKJY',20)
 setup,render,_,dst,frame,trace,due=api(b'VKAP',7)
 reset,main,h16,heads=api(b'VKFR',4)
 phase,track,cls,event,load,prepare,palette=api(b'VKSE',7)
 choice,mode,view,manual,option,seed=api(b'VKMN',6)
 active,*_=api(b'VKFO',7)
 EXEC,POT,PORT,IO,STOP,STACK,EV=0xe10000,0xe20000,0xe30000,0xe31000,0xef1000,0xef0000,0xed0000
 def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(a,x):u.mem_write(a,struct.pack('>I',x&0xffffffff))
 put(4,EXEC)
 regs=[UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
 def call(pc):
  saved=[u.reg_read(r) for r in regs]
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK);put(STACK,STOP)
  u.emu_start(pc,STOP,count=10000000);assert u.reg_read(UC_M68K_REG_PC)==STOP,hex(u.reg_read(UC_M68K_REG_PC))
  if pc in [op,cl,update,poll]:assert saved==[u.reg_read(r) for r in regs]
 def fresh():return dict(fault=None,port=False,request=False,device=False,ctype=0,forbid=0,potmask=0xc000,potbits=0,writes=[],frees=[])
 state=fresh()
 def stub(uc,pc,size,data):
  s=state;d0=u.reg_read(UC_M68K_REG_D0);d1=u.reg_read(UC_M68K_REG_D1);a0=u.reg_read(UC_M68K_REG_A0);a1=u.reg_read(UC_M68K_REG_A1);ret=0
  if POT-18<=pc<POT:
   if pc==POT-6:assert d0==0xc000;s['potbits']=ret=s['potmask']
   elif pc==POT-12:assert d0==s['potbits'];s['frees'].append(d0);s['potbits']=0
   else:assert pc==POT-18 and d1==0xc000 and s['potbits']==0xc000;s['writes'].append((d0,d1))
  else:
   off=pc-EXEC
   if off==-666:
    if s['fault']!='port':s['port']=True;ret=PORT
   elif off==-654:
    assert s['port'] and a0==PORT and d0==48
    if s['fault']!='request':s['request']=True;ret=IO;u.mem_write(IO,bytes(48))
   elif off==-444:
    assert s['request'] and a1==IO and d0==1
    ret=-1 if s['fault']=='open' else 0;s['device']=not ret
   elif off==-450:assert s['device'] and not u.mem_read(owned,1)[0];s['device']=False
   elif off==-660:assert s['request'] and not s['device'];s['request']=False
   elif off==-672:assert s['port'] and not s['request'];s['port']=False
   elif off==-132:s['forbid']+=1
   elif off==-138:s['forbid']-=1;assert s['forbid']==0
   elif off==-498:ret=0 if s['fault']=='resource' else POT
   elif off==-456:
    assert s['device'] and a1==IO;cmd=struct.unpack('>H',u.mem_read(IO+28,2))[0];ptr=rd(IO+40)
    if s['fault']==f'cmd{cmd}':ret=-1
    elif cmd==10:u.mem_write(ptr,bytes([s['ctype']]))
    elif cmd==11:s['ctype']=u.mem_read(ptr,1)[0]
    else:raise AssertionError(cmd)
   else:raise AssertionError(hex(pc))
  u.reg_write(UC_M68K_REG_D0,ret&0xffffffff);sp=u.reg_read(UC_M68K_REG_A7)
  u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
 u.hook_add(UC_HOOK_CODE,stub,begin=EXEC-700,end=EXEC)
 u.hook_add(UC_HOOK_CODE,stub,begin=POT-18,end=POT-6)
 reads=set();writes=[]
 def hardware(uc,access,address,size,value,data):
  if access==16:reads.add((address,size))
  else:writes.append((address,size,value))
 u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,hardware,begin=0xbfd000,end=0xbfffff)
 u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,hardware,begin=0xdff000,end=0xdfffff)
 def hardware_state(bits):
  right,left,down,up=[bool(bits&(1<<i)) for i in range(4)]
  joy=(left*2+(up^left))*256+right*2+(down^right)
  u.mem_write(0xdff00c,struct.pack('>H',joy));u.mem_write(0xbfe001,bytes([0x7f if bits&0x400000 else 0xff]))
  u.mem_write(0xdff016,struct.pack('>H',0xbfff if bits&0x800000 else 0xffff))
 hardware_state(0);call(setup);call(op);assert rd(backendp)==1 and state['ctype']==3
 for directions in range(16):
  for buttons in [0,0x400000,0x800000,0xc00000]:
   bits=directions|buttons;hardware_state(bits);call(poll);assert rd(raw)==bits,(bits,rd(raw))
 call(cl);call(cl)
 assert state['ctype']==0 and state['potbits']==0 and state['writes']==[(0xc000,0xc000),(0xc000,0xc000)]
 # Partial startup failures cannot steal a busy port or leak resources.
 for fault in ['port','request','open','cmd10','busy','cmd11']:
  state=fresh();state.update(fault=fault,ctype=3 if fault=='busy' else 0)
  call(op);call(cl)
  assert not any(state[x] for x in ['port','request','device','forbid','potbits'])
  assert state['ctype']==(3 if fault=='busy' else 0) and rd(backendp)==0 and rd(io)==0
 # Button 1 remains usable when optional second-button bits are unavailable.
 for mask in [0,0x4000,0x8000]:
  state=fresh();state['potmask']=mask;call(op);hardware_state(0xc00009);call(poll)
  assert rd(raw)==0x400009 and u.mem_read(second,1)==b'\0'
  call(cl);assert state['frees']==([mask] if mask else []) and not state['writes']
 state=fresh();state['fault']='resource';call(op);call(cl)
 def mapped(value,phase_value=3,clear=True):
  put(phase,phase_value)
  if clear:u.mem_write(event,b'\0')
  u.reg_write(UC_M68K_REG_D0,value);call(mapping)
  return bytes(u.mem_read(keys,4)),u.mem_read(event,1)[0]
 u.mem_write(active,b'\0');mapped(0)
 assert mapped(0x40000a)==(b'\xff\0\xff\0',0)
 assert mapped(0x800005)==(b'\0\xff\0\xff',0)
 assert mapped(0)==(bytes(4),0)
 assert mapped(8,0)==(bytes(4),0x4c)
 assert mapped(8,0)==(bytes(4),0)
 mapped(0,0);assert mapped(0x400000,0)[1]==0x44
 assert mapped(0x400000,3)[1]==0
 mapped(0,0);assert mapped(0x800000,0)[1]==0x37
 mapped(0,0);u.mem_write(event,b'\x13');assert mapped(8,0,False)[1]==0x13
 u.mem_write(active,b'\xff');mapped(0);assert mapped(0x400000)[1]==0x44
 u.mem_write(active,b'\0');mapped(0)
 def keyboard(code):
  u.mem_write(EV,struct.pack('>IBBHHhhII',0,1,0,code,0,0,0,0,0))
  u.reg_write(UC_M68K_REG_A0,EV);u.reg_write(UC_M68K_REG_A1,tab);call(handler)
  assert u.reg_read(UC_M68K_REG_D0)==EV and u.mem_read(EV+4,1)==b'\0'
 u.mem_write(event,b'\x44');keyboard(0x58);assert u.mem_read(event,1)==b'\x44'
 keyboard(0xd8);keyboard(0x4c);assert u.mem_read(event,1)==b'\x4c' and u.mem_read(kbd,1)==b'\xff'
 keyboard(0xcc);assert u.mem_read(kbd,1)==b'\0'
 keyboard(0x42);assert u.mem_read(tab,1)==b'\xff';keyboard(0xc2);assert u.mem_read(tab+1,1)==b'\0'
 keyboard(0x45);assert u.mem_read(tab+2,1)==b'\xff';u.mem_write(event,b'\0')
 put(track,0);put(cls,1);call(load);call(reset);put(phase,3);put(due,1)
 state=fresh();hardware_state(0);call(op);hardware_state(2)
 u.mem_write(kbd,b'\xff\0\0\0');call(render)
 def flags():return bytes(u.mem_read(trace+4+(rd(trace)-1)*44+20,4))
 assert flags()==b'\xff\0\xff\0' and bytes(u.mem_read(kbd,4))==b'\xff\0\0\0'
 u.mem_write(kbd,bytes(4));call(render);assert flags()==b'\0\0\xff\0'
 hardware_state(0);call(render);assert flags()==bytes(4);call(cl)
 assert not writes and reads=={(0xdff016,2),(0xdff00c,2),(0xbfe001,1)},(reads,writes)
 reports.append(dict(backend=backend,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
  hardware_cases=64,partial_failure_cases=6,busy_port_preserved=True,optional_button_allocation=True,
  double_close=True,held_edges=True,keyboard_priority_and_independence=True,esc_tab=True,
  port_reads=[hex(a) for a,s in sorted(reads)],direct_hardware_writes=0,
  scope='real assembled input code, audited OS stubs and emulated controller registers'))
 print(backend,'controller lifecycle/mapping PASS',flush=True)
(R/'analysis/controls-input-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
