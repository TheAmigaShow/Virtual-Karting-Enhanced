"""Run assembled audio.device adapter with audited Exec stubs and original samples."""
from pathlib import Path
import struct,json,os,hashlib
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from scenery import load_hunks
import sys
R=Path.cwd()
binary=R/'build'/('VK2-'+sys.argv[1])
u,b=load_hunks(binary,memory_size=0x1000000)
u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
code=bytes(u.mem_read(b[0],131072))
setup,step,paint,main,dst,keys,res,config,reset,handler,tab=struct.unpack_from('>11I',code,code.index(b'V2TK')+4)
choice,samples,phase,impact,bestlap,hazard=struct.unpack_from('>6I',code,code.index(b'V2AU')+4)
status,updates,effects,pending,hw,op,update,close=struct.unpack_from('>8I',code,code.index(b'VKAU')+4)
EXEC=0xe10000;CHIP=0x900000;PORT=0x910000;IO=0x910100;writes=[];pervol=[];waits=[];freed=[]
def put(a,n):u.mem_write(a,struct.pack('>I',n&0xffffffff))
def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
def word(a):return struct.unpack('>H',u.mem_read(a,2))[0]
def call(pc):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
 u.emu_start(pc,0xef1000,count=10000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
put(4,EXEC)
def stub(uc,pc,size,data):
 off=pc-EXEC;a0=u.reg_read(UC_M68K_REG_A0);a1=u.reg_read(UC_M68K_REG_A1);d0=u.reg_read(UC_M68K_REG_D0);result=0
 if off==-198:assert d0==42724 and u.reg_read(UC_M68K_REG_D1)==2;result=CHIP
 elif off==-666:result=PORT
 elif off==-654:assert d0==68;u.mem_write(IO,bytes(68));put(IO+14,PORT);u.mem_write(IO+18,struct.pack('>H',68));result=IO
 elif off==-444:
  assert word(a1+28)==32 and u.mem_read(a1+30,1)==b'@'
  assert u.mem_read(rd(a1+34),1)==b'\x0f';put(a1+20,0x920000);put(a1+24,15);u.mem_write(a1+32,b'\0*')
 elif off==-462:
  assert word(a1+28)==3 and u.mem_read(a1+30,1)==b'\x10'
  w=dict(request=a1,unit=rd(a1+24),data=rd(a1+34),length=rd(a1+38),period=word(a1+42),volume=word(a1+44),cycles=word(a1+46));writes.append(w)
  assert CHIP<=w['data']<CHIP+42724 and w['data']+w['length']<=CHIP+42724 and w['length']%2==0
 elif off==-456:
  assert word(a1+28)==12;pervol.append((rd(a1+24),word(a1+42),word(a1+44)))
 elif off==-474:waits.append(a1)
 elif off in [-480,-450,-660,-672]:pass
 elif off==-210:freed.append((a1,d0))
 else:raise AssertionError(off)
 u.reg_write(UC_M68K_REG_D0,result);sp=u.reg_read(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
u.hook_add(UC_HOOK_CODE,stub,begin=EXEC-1000,end=EXEC)
call(setup);call(op);assert rd(status)==0 and len(writes)==3
assert bytes(u.mem_read(CHIP,42724))==bytes(u.mem_read(samples,42724))
put(phase,3);u.mem_write(hw+0xa6,struct.pack('>HH',400,32));call(update);assert (1,400,32) in pervol
put(keys,0xff000000)
for i in range(30):
 call(step);call(update)
assert len(set(p for unit,p,v in pervol if unit==1 and v>0))>5
# Simulate actual contact through the original collision branch.
for source,table,count in [(0xceaa,0xd0c6,4),(0xc83a,0xd116,48),(0xd6d6,0xd426,1)]:
 hook=rd(main+source+2)
 if source==0xceaa:
  u.mem_write(main+0x795e,b'\xff')
  call(main+0xce3c)
 else:
  u.reg_write(UC_M68K_REG_A0,main+table)
  u.emu_start(hook,main+source+6,count=20)
 assert u.mem_read(pending,1)==b'\xff'
 n=len(writes);call(update);queued=writes[n:];assert len(queued)==count
 for i,w in enumerate(queued):
  p,l,period,vol=struct.unpack('>4I',u.mem_read(main+table+16+i*16,16))
  assert (w['unit'],w['data'],w['length'],w['period'],w['volume'],w['cycles'])==(4,CHIP+p-samples,l,period,vol,1)
put(phase,1);call(update);assert pervol[-1][2]==0
call(close);assert freed==[(CHIP,42724)]
assert set(w['request'] for w in writes)<=set(waits),'outstanding audio request at FreeMem'
report=dict(loop_channels=[0,1,3],sample_bytes=42724,chip_samples='byte exact',collision_segments=4,best_lap_segments=48,off_track_segments=1,segment_parameters='exact original pointers, lengths, periods and volumes',cleanup='every request reaped before freeing Chip RAM',scope='assembled adapter with Exec stubs; native output checked separately')
report['binary_sha256']=hashlib.sha256(binary.read_bytes()).hexdigest()
(R/'analysis'/(binary.name+'-requests.json')).write_text(json.dumps(report,indent=2))
print(report)
