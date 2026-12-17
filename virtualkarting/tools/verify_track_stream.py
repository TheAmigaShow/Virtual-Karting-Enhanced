"""Actual linked loader with DOS-call emulation, all resources and failure/retry paths."""
from pathlib import Path
import struct,json,hashlib
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];data=(R/'build/VK-Tracks.dat').read_bytes();meta=json.loads((R/'analysis/track-stream-build.json').read_text());out=[]
for backend in ['AGA','RTG']:
 name='VK-TrackStream-'+backend;u,b=load_hunks(R/'build'/name,memory_size=0x4000000)
 def read(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def tag(s,n):
  for base in b:
   buf=bytes(u.mem_read(base,80000 if base==b[0] else 4096));p=buf.find(s)
   if p>=0:return struct.unpack('>'+str(n)+'I',u.mem_read(base+p+4,4*n))
  raise AssertionError(s)
 load,status,ready,loaded,mip,trackbuf,ai,route,error_draw,expected_header,expected_entries=tag(b'VKTL',11)
 phase,track,cls,event,session_load,prepare,palette=tag(b'VKSE',7)
 active,*_=tag(b'VKFO',7)
 execbase=0x3e00000;dosbase=0x3d00000;put(4,execbase)
 state={'bytes':data,'open':False,'pos':0,'reads':[],'missing':False,'short':False,'close_fail':False,'seek_fail':False,'library_fail':False}
 ops={execbase-552:'library',execbase-414:'unlibrary',dosbase-30:'open',dosbase-36:'close',dosbase-42:'read',dosbase-66:'seek'}
 for pc in ops:u.mem_write(pc,b'\x4e\x75')
 def oscall(uc,pc,size,arg):
  op=ops[pc];d1=uc.reg_read(UC_M68K_REG_D1);d2=uc.reg_read(UC_M68K_REG_D2);d3=uc.reg_read(UC_M68K_REG_D3);ret=0
  if op=='library':ret=0 if state['library_fail'] else dosbase
  elif op=='open':
   assert bytes(uc.mem_read(d1,24)).startswith(b'PROGDIR:VK-Tracks.dat\0')
   assert not state['open'];state['pos']=0;ret=0 if state['missing'] else 1;state['open']=bool(ret)
  elif op=='read':
   assert d1==1 and state['open'];p=state['pos'];chunk=state['bytes'][p:p+d3]
   if state['short'] and d3>48:chunk=chunk[:-1]
   uc.mem_write(d2,chunk);ret=len(chunk);state['pos']+=ret;state['reads'].append((p,d3,ret))
  elif op=='seek':
   assert state['open'];ret=state['pos']
   if state['seek_fail']:ret=0xffffffff
   else:
    off=d2 if d2<0x80000000 else d2-0x100000000
    state['pos']=(0 if d3==0xffffffff else len(state['bytes']) if d3==1 else state['pos'])+off
  elif op=='close':assert state['open'];state['open']=False;ret=0 if state['close_fail'] else 0xffffffff
  uc.reg_write(UC_M68K_REG_D0,ret&0xffffffff)
 for pc in ops:u.hook_add(UC_HOOK_CODE,oscall,begin=pc,end=pc)
 def call(fn):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3f00000);put(0x3f00000,0x3f10000)
  u.emu_start(fn,0x3f10000,count=20000000);assert u.reg_read(UC_M68K_REG_PC)==0x3f10000
  assert not state['open']
 def valid(t,c):
  state['reads']=[];put(track,t);put(cls,c);u.mem_write(mip+174080,b'GUARD123');call(session_load)
  assert read(status)==0 and read(ready)==1 and read(loaded)==t
  assert u.reg_read(UC_M68K_REG_D0)==0
  assert bytes(u.mem_read(trackbuf,0x95180))==(R/f'build/session-track-{t}.bin').read_bytes()
  assert bytes(u.mem_read(mip,174080))==(R/f'work/filter-extra/track-{t}.mips').read_bytes()
  k=1-c;wanted=bytearray((R/f'build/session-ai-{t}-{k}.bin').read_bytes())
  for i in range(5):struct.pack_into('>I',wanted,i*4,(struct.unpack_from('>I',wanted,i*4)[0]+ai+40)&0xffffffff)
  assert bytes(u.mem_read(ai,len(wanted)))==wanted
  wanted=(R/f'build/session-route-{t}-{k}.bin').read_bytes();assert bytes(u.mem_read(route,len(wanted)))==wanted
  assert bytes(u.mem_read(mip+174080,8))==b'GUARD123'
  entry=meta['data']['entries'][t*2+k];assert len(state['reads'])==6
  assert [(a,n) for a,n,r in state['reads'][2:]]==[(entry[i],entry[i+1]) for i in range(0,12,3)]
  return sum(r for _,_,r in state['reads'])
 good=[]
 for t,c in [(0,0),(0,1),(1,0),(1,1),(2,0),(2,1),(0,1),(2,0)]:good.append({'track':t,'class':c,'bytes_read':valid(t,c)})
 failures=[]
 for kind in ['missing','truncated','header','directory','track_corrupt','mip_corrupt','ai_corrupt','route_corrupt','short','seek_fail','close_fail','library_fail']:
  state.update(bytes=data,missing=False,short=False,seek_fail=False,close_fail=False,library_fail=False)
  put(track,0);put(cls,1)
  if kind in state:state[kind]=True
  elif kind=='truncated':state['bytes']=data[:-1]
  else:
   bad=bytearray(data);off={'header':4,'directory':16,'track_corrupt':meta['data']['entries'][0][0]+99,'mip_corrupt':meta['data']['entries'][0][3]+99,'ai_corrupt':meta['data']['entries'][0][6]+99,'route_corrupt':meta['data']['entries'][0][9]+99}[kind];bad[off]^=1;state['bytes']=bytes(bad)
  # Exercise the real menu-to-race entry. Failure must remain in the menu.
  put(phase,0);put(phase+12,1);u.mem_write(event,b'\x44');call(prepare)
  assert read(status)!=0 and read(ready)==0 and read(loaded)==0xffffffff
  assert read(phase)==0 and u.mem_read(active,1)==b'\0',kind
  failures.append(kind)
  state.update(bytes=data,missing=False,short=False,seek_fail=False,close_fail=False,library_fail=False);valid(0,1)
 out.append({'backend':backend,'sha256':hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),'exact_resources':good,'failure_and_retry_cases':failures,'closed_all_handles':True,'only_selected_payloads_read':True,'mip_write_guard':True})
 (R/'analysis/track-stream-loader-verification.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS',backend,len(good),'resource sequences;',len(failures),'failure/retry cases',flush=True)
