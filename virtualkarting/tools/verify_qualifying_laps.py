"""Controlled original lap transitions: qualifying stays live beyond five laps."""
import json,struct
from pathlib import Path
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for backend in ['AGA','RTG']:
 u,b=load_hunks(R/f'build/VK-Menus-{backend}',memory_size=0x1000000)
 u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
 code=bytes(u.mem_read(b[0],65536))
 def api(tag,n):return struct.unpack_from(f'>{n}I',code,code.index(tag)+4)
 setup,render,keys,dst,frame,trace,due=api(b'VKAP',7)
 reset,main,h16,heads=api(b'VKFR',4)
 phase,track,cls,event,load,prepare,palette=api(b'VKSE',7)
 choice,mode,view,manual,option,seed=api(b'VKMN',6)
 _,_,_,_,hardware,*_=api(b'VKAU',8)
 def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def put(a,n):u.mem_write(a,struct.pack('>I',n&0xffffffff))
 def call(pc):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xef0000);put(0xef0000,0xef1000)
  u.emu_start(pc,0xef1000,count=10000000);assert u.reg_read(UC_M68K_REG_PC)==0xef1000
 call(setup)
 slot=rd(main+0x7b22)
 def lap():
  old=rd(slot);put(slot,0xef8000);put(0xef8000,0xef1000)
  u.reg_write(UC_M68K_REG_A7,hardware+0x1c9)
  u.emu_start(main+0x8a86,0xef1000,count=1000000)
  assert u.reg_read(UC_M68K_REG_PC)==0xef1000
  put(slot,old)
 for t in range(3):
  for c in range(2):
   put(track,t);put(cls,c);put(mode,0);put(view,0);call(load);call(reset);put(phase,3)
   race_records=bytes(u.mem_read(main+0x3680,48))
   put(main+0x75f0,0);put(main+0x75fc,1200);put(main+0x9460,0)
   lap();assert rd(main+0x75f0)==1 and rd(main+0x7604)==1200
   put(main+0x75fc,1100);lap();assert rd(main+0x7604)==1100
   put(main+0x75f0,5);put(main+0x75fc,1000);lap()
   assert rd(main+0x75f0)==6 and rd(main+0x7604)==1000
   put(main+0x75fc,301);put(main+0x57e4,-1000);put(due,1);call(render)
   assert rd(phase)==3 and u.mem_read(main+0x7622,1)==b'\0'
   put(due,0);u.mem_write(event,b'\x44');call(render)
   assert rd(phase)==4 and rd(main+0x3668+(2*t+c)*4)==1000
   assert bytes(u.mem_read(main+0x3680,48))==race_records
   reports.append(dict(backend=backend,track=t,cc=125 if c else 100,
    first_lap=True,improved_lap=True,sixth_lap_still_live=True,
    qualifying_record=1000,race_records_unchanged=True,grid_slot=rd(main+0x5254),
    scope='controlled original lap handler, not a driven full lap'))
 print(backend,'qualifying lap transitions PASS',flush=True)
(R/'analysis/menus-lap-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
