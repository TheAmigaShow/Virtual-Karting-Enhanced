"""Replay earned five-lap inputs through every rendered frame of release builds.

Only menu configuration, input flags and elapsed-tick counts are supplied.
No player coordinates, race timers, lap counters or finish flags are injected.
DOS stubs validate save/load in memory; native DOS is tested separately.
"""
import hashlib,json,struct,sys,os
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
backend=sys.argv[1] if len(sys.argv)>1 else 'AGA'
kart_class=int(sys.argv[2]) if len(sys.argv)>2 else 1
assert kart_class in [0,1]
suffix='' if kart_class else '-100cc'
binary=R/f"build/{os.environ.get('VK_BUILD_PREFIX','VK-Music')}-{backend}"
fixture=R/f'tests/fixtures/driving/track0-{125 if kart_class else 100}cc.keys'
inputs=fixture.read_bytes()
u,b=load_hunks(binary,memory_size=0x1000000)
u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
code=bytes(u.mem_read(b[0],65536))
def api(tag,n):return struct.unpack_from(f'>{n}I',code,code.index(tag)+4)
setup,render,keys,dst,frame,trace,due=api(b'VKAP',7)
reset,main,h16,heads=api(b'VKFR',4)
phase,track,cls,event,load_track,prepare,palette=api(b'VKSE',7)
choice,mode,view,manual,option,seed=api(b'VKMN',6)
init,collect,load,save,generation,slot,dirty,status=api(b'VKRC',8)
DOS,STOP,STACK=0xe10000,0xef1000,0xef0000
def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
def call(pc):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK)
 u.reg_write(UC_M68K_REG_A6,DOS);put(STACK,STOP)
 u.emu_start(pc,STOP,count=10000000)
 assert u.reg_read(UC_M68K_REG_PC)==STOP,hex(u.reg_read(UC_M68K_REG_PC)-main)
files={};handles={}
def stub(uc,pc,size,data):
 off=pc-DOS;d1,d2,d3=[u.reg_read(r) for r in (UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3)]
 result=0
 if off==-30:
  name=bytes(u.mem_read(d1,128)).split(b'\0')[0].decode()
  assert name in ['PROGDIR:vk-records.0','PROGDIR:vk-records.1']
  if d2==1006:files[name]=b''
  if name in files:result=100+len(handles);handles[result]=name
 elif off==-48:files[handles[d1]]=bytes(u.mem_read(d2,d3));result=d3
 elif off==-42:
  data=files[handles[d1]][:d3];u.mem_write(d2,data);result=len(data)
 elif off==-36:del handles[d1];result=1
 elif off!=-948:raise AssertionError(off)
 u.reg_write(UC_M68K_REG_D0,result);sp=u.reg_read(UC_M68K_REG_A7)
 u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
u.hook_add(UC_HOOK_CODE,stub,begin=DOS-1000,end=DOS)
call(setup);put(track,0);put(cls,kart_class);put(due,0)
u.mem_write(event,b'\x44');call(render) # Main -> race flyover.
u.mem_write(event,b'\x44');call(render) # Skip -> original fresh start.
assert rd(phase)==3 and rd(main+0x9460)==150
changes=[];last=0xffffffff;checkpoints=[]
for k in range(len(inputs)//4):
 u.mem_write(keys,inputs[k*4:k*4+4]);put(due,1);call(render)
 lap=rd(main+0x75f0)
 if lap!=last:
  changes.append(dict(tick=k,lap=lap,last_lap=rd(main+0x7600),total=rd(main+0x7608)))
  print(backend,changes[-1],flush=True);last=lap
 if k%500==0:
  checkpoints.append(dict(tick=k,frame_sha256=hashlib.sha256(u.mem_read(dst,64000)).hexdigest()))
 if rd(phase)==4:break
assert rd(phase)==4 and rd(main+0x75f0)==5,(backend,k,rd(phase),rd(main+0x75f0))
assert [x['lap'] for x in changes]==list(range(6)),changes
laps=[x['last_lap'] for x in changes[1:]]
total=rd(main+0x7608);best=rd(main+0x7604)
assert total==sum(laps) and best==min(laps),(total,best,laps)
assert rd(main+0x761c)==2 # Original successful finish reason.
records=bytes(u.mem_read(main+0x3668,72));values=struct.unpack('>18I',records)
record_slots=[6+kart_class,12+kart_class]
assert values[record_slots[0]]==best and values[record_slots[1]]==total
assert all(v==0xf0000 for i,v in enumerate(values) if i not in record_slots)
result_frame=bytes(u.mem_read(dst,64000))
for _ in range(20):put(due,1);call(render)
assert rd(main+0x7608)==total and bytes(u.mem_read(dst,64000))==result_frame
call(save);assert rd(status)==1 and not handles
call(init);call(load);assert bytes(u.mem_read(main+0x3668,72))==records and not handles
# R starts another fresh race; M and main entry/skip work repeatedly afterwards.
for _ in range(3):
 u.mem_write(event,b'\x13');call(render)
 assert rd(phase)==3 and rd(main+0x9460)==150 and rd(main+0x7608)==0
 u.mem_write(event,b'\x37');call(render);assert rd(phase)==0
 put(choice,1);u.mem_write(event,b'\x44');call(render)
 u.mem_write(event,b'\x44');call(render)
 assert rd(phase)==3 and rd(main+0x9460)==150 and rd(main+0x7608)==0
 assert bytes(u.mem_read(main+0x3668,72))==records
pal=(R/'build/integration-palette.rgb').read_bytes()
(R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','driven-race')}-{backend.lower()}{suffix}-results.ppm").write_bytes(b'P6\n320 200\n255\n'+b''.join(pal[x*3:x*3+3] for x in result_frame))
report=dict(backend=backend,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
 input_sha256=hashlib.sha256(inputs).hexdigest(),track=0,cc=125 if kart_class else 100,rendered_ticks=k+1,
 lap_transitions=changes,lap_times= laps,total_ticks=total,best_lap_ticks=best,
 finish_reason=2,results_sha256=hashlib.sha256(result_frame).hexdigest(),checkpoints=checkpoints,
 records_saved_reloaded=True,repeated_restart_menu=True,results_frozen=True,
 scope='unmodified release CPU code, every frame rendered, keys only; DOS stubs, no native display/audio timing')
(R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','driven-race')}-{backend.lower()}{suffix}-verification.json").write_text(json.dumps(report,indent=2)+'\n')
print(backend,'five-lap rendered replay PASS',flush=True)
