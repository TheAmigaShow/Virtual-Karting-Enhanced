"""Execute the actual ptplayer + SFX adapters, with OS calls audited by stubs.

CIA callbacks are invoked explicitly. This is not an audio waveform emulator.
"""
import hashlib,json,struct,os
from pathlib import Path
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for backend in ['AGA','RTG']:
 binary=R/f"build/{os.environ.get('VK_BUILD_PREFIX','VK-Music')}-{backend}";u,b=load_hunks(binary,memory_size=0x1000000)
 code=bytes(u.mem_read(b[0],65536))
 def api(tag,n):return struct.unpack_from(f'>{n}I',code,code.index(tag)+4)
 setup,*_=api(b'VKAP',7)
 phase,track,cls,event,load,prepare,palette=api(b'VKSE',7)
 choice,mode,*_=api(b'VKMN',6)
 active,*_=api(b'VKFO',7)
 op,update,close,owner,status,buffer,installed,starts,stops,history,failures,install,init,end,remove,enable=api(b'VKMU',16)
 _,_,_,_,hardware,fxopen,fxupdate,fxclose=api(b'VKAU',8)
 EXEC,CIA,STOP,STACK=0xe10000,0xe20000,0xef1000,0xef0000
 allocations={};requests=set();ports=set();signals=set();handlers={};device=None
 next_memory=0x900000;next_request=0xa00000;pending=set();calls=[];fail_install=False;dma=[];dma_mask=0
 def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(a,n):u.mem_write(a,struct.pack('>I',n&0xffffffff))
 def word(a):return struct.unpack('>H',u.mem_read(a,2))[0]
 def reg(r):return u.reg_read(r)
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK);put(STACK,STOP)
  u.emu_start(pc,STOP,count=1000000);assert reg(UC_M68K_REG_PC)==STOP,hex(reg(UC_M68K_REG_PC))
 put(4,EXEC);u.mem_write(EXEC+531,b'\x32');put(EXEC+276,0x880000)
 u.mem_write(0xbfe001,b'\x02')
 def stub(uc,pc,size,data):
  global next_memory,next_request,device
  off=pc-EXEC;d0=reg(UC_M68K_REG_D0);d1=reg(UC_M68K_REG_D1);a0=reg(UC_M68K_REG_A0);a1=reg(UC_M68K_REG_A1);result=0
  if CIA-30<=pc<CIA:
   off=pc-CIA
   if off==-6:
    assert d0 in [0,1] and d0 not in handlers
    handlers[d0]=(a1,rd(a1+18))
   elif off==-12:assert handlers.pop(d0)[0]==a1
   elif off==-18:pass
   else:raise AssertionError(off)
  elif off==-198:
   assert d1==2 and d0 in [39336,42724]
   result=next_memory;next_memory+=0x10000;allocations[result]=d0
  elif off==-210:
   assert not pending and not handlers,'free while DMA or callbacks still live'
   assert allocations.pop(a1)==d0
  elif off==-666:result=0x990000;assert result not in ports;ports.add(result)
  elif off==-672:ports.remove(a0)
  elif off==-654:
   result=next_request;next_request+=0x100;requests.add(result);u.mem_write(result,bytes(d0));put(result+14,a0)
  elif off==-660:requests.remove(a0)
  elif off==-330:result=5;assert result not in signals;signals.add(result)
  elif off==-336:signals.remove(d0)
  elif off==-498:result=CIA
  elif off==-444:
   assert word(a1+28)==32 and u.mem_read(a1+30,1)==b'@'
   assert device is None,'two audio owners'
   if fail_install:result=0xffffffff
   else:
    device=a1;put(a1+20,0x870000);put(a1+24,15);u.mem_write(a1+32,b'\0\x2a')
  elif off==-450:assert device==a1;device=None
  elif off==-462:
   assert device is not None and word(a1+28)==3
   assert a1 not in pending;pending.add(a1)
  elif off==-480:assert a1 in pending
  elif off==-474:pending.remove(a1)
  elif off==-456:assert device is not None and word(a1+28)==12
  else:raise AssertionError(hex(pc))
  calls.append((pc,a1))
  u.reg_write(UC_M68K_REG_D0,result&0xffffffff)
  sp=reg(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
 u.hook_add(UC_HOOK_CODE,stub,begin=EXEC-1000,end=EXEC)
 u.hook_add(UC_HOOK_CODE,stub,begin=CIA-30,end=CIA)
 def writes(uc,kind,addr,size,value,data):
  global dma_mask
  if addr==0xdff096:
   dma_mask=(dma_mask|(value&15)) if value&0x8000 else (dma_mask&~(value&15))
  if addr in [0xdff0a0,0xdff0b0,0xdff0c0,0xdff0d0] and size==4:
   dma.append((value,(addr-0xdff0a0)//16,dma_mask))
 u.hook_add(UC_HOOK_MEM_WRITE,writes,begin=0xdff096,end=0xdff0da)
 call(setup);call(op)
 assert rd(owner)==0 and rd(status)==1 and len(handlers)==2
 def play(song):
  assert rd(owner)==song and rd(buffer) in allocations
  begin=len(dma)
  for _ in range(4000):
   call(handlers[0][1]);call(handlers[1][1]);call(handlers[1][1])
  assert len(dma)>begin,'no sample DMA pointers from actual ptplayer'
  assert any(p for p,_,_ in dma[begin:])
  for p,ch,mask in dma[begin:]:
   if p==0:assert not mask&(1<<ch),'zero pointer on an active DMA channel'
   else:assert rd(buffer)<=p<rd(buffer)+39336 and p%2==0
  assert all(0<=word(a)<=64 for a in [0xdff0a8,0xdff0b8,0xdff0c8,0xdff0d8])
 play(0)
 put(phase,3);put(mode,1);u.mem_write(active,b'\xff');call(update);play(4)
 u.mem_write(active,b'\0');call(update)
 assert rd(owner)==5 and not handlers and not signals and len(pending)==3
 put(phase,0);call(update);play(1)
 put(phase,3);put(mode,0);u.mem_write(active,b'\xff');call(update);play(3)
 u.mem_write(active,b'\0');call(update);assert len(pending)==3
 put(phase,4);call(update);assert device is None and not pending
 put(phase,0);call(update);play(2)
 call(close);call(close)
 assert not any([allocations,requests,ports,signals,handlers,pending]) and device is None
 assert rd(starts)==rd(stops)==5 and rd(history)==31 and rd(failures)==0 and rd(buffer)==0
 assert u.mem_read(0xbfe001,1)[0]&2
 # Failed installation must not invoke removal, hold resources or stop SFX.
 fail_install=True;call(op);assert rd(status)==0xffffffff and not handlers and device is None
 fail_install=False;put(phase,3);call(update);assert rd(owner)==5 and len(pending)==3
 call(close);assert not any([allocations,requests,ports,signals,handlers,pending]) and device is None
 reports.append(dict(backend=backend,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
  modules_played=5,ticks_per_module=4000,chip_pointer_checks=len(dma),exclusive_audio_ownership=True,
  repeated_transitions=True,double_close_safe=True,failed_install_cleanup=True,
  restored_filter=True,scope='actual ptplayer/CIA callbacks and SFX code with OS stubs'))
 print(backend,'actual ptplayer / ownership PASS',flush=True)
(R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','music')}-player-verification.json").write_text(json.dumps(reports,indent=2)+'\n')
