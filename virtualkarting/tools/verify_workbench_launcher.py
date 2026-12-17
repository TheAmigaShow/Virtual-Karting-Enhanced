"""Execute launcher entry/exit and failure paths with Exec/DOS stubs."""
from pathlib import Path
import hashlib,json,struct
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for mode in ['AGA','RTG']:
 cases=[]
 for cli in [False,True]:
  for failure in ['none','dos','load']+([] if cli else ['args','lock']):
   u,b=load_hunks(R/f'build/VirtualKarting-{mode}')
   EXEC,DOS,PROC,MSG,ARG,SP,STOP=0x300000,0x310000,0x320000,0x321000,0x322000,0x3e0000,0x3f0000
   def put(a,v):u.mem_write(a,struct.pack('>I',v))
   def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
   def reg(r):return u.reg_read(r)
   put(4,EXEC);put(PROC+172,1 if cli else 0);put(MSG+28,0 if failure=='args' else 1);put(MSG+36,ARG);put(ARG,123)
   calls=[];current=[456]
   def hook(u,pc,size,data):
    base=EXEC if pc<EXEC else DOS
    off=pc-base;result=0;calls.append((base,off))
    if base==EXEC:
     if off==-294:assert reg(UC_M68K_REG_A1)==0;result=PROC
     elif off in [-384,-372]:
      assert reg(UC_M68K_REG_A0)==PROC+92;result=MSG
     elif off==-552:
      assert bytes(u.mem_read(reg(UC_M68K_REG_A1),12))==b'dos.library\0';result=0 if failure=='dos' else DOS
     elif off==-414:assert reg(UC_M68K_REG_A1)==DOS
     elif off==-132:pass
     elif off==-378:
      assert reg(UC_M68K_REG_A1)==MSG and calls[-2]==(EXEC,-132)
     else:raise AssertionError(off)
    else:
     if off==-96:assert reg(UC_M68K_REG_D1)==123;result=0 if failure=='lock' else 789
     elif off==-594:result=current[0];current[0]=reg(UC_M68K_REG_D1)
     elif off==-90:assert reg(UC_M68K_REG_D1)==789 and current[0]==456
     elif off==-150:
      assert bytes(u.mem_read(reg(UC_M68K_REG_D1),20)).split(b'\0')[0]==('PROGDIR:VK-Intro-'+mode).encode();result=0 if failure=='load' else 999
     elif off==-504:
      assert reg(UC_M68K_REG_D1)==999 and reg(UC_M68K_REG_D2)==65536
      assert reg(UC_M68K_REG_D4)==1 and bytes(u.mem_read(reg(UC_M68K_REG_D3),1))==b'\n'
      result=7
     elif off==-156:assert reg(UC_M68K_REG_D1)==999
     else:raise AssertionError(off)
    u.reg_write(UC_M68K_REG_D0,result)
    sp=reg(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
   u.hook_add(UC_HOOK_CODE,hook,begin=EXEC-1000,end=EXEC-1)
   u.hook_add(UC_HOOK_CODE,hook,begin=DOS-1000,end=DOS-1)
   saved=[UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
   for i,r in enumerate(saved):u.reg_write(r,0xabc000+i)
   u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,SP);put(SP,STOP)
   u.emu_start(b[0],STOP,count=10000)
   assert reg(UC_M68K_REG_PC)==STOP and reg(UC_M68K_REG_A7)==SP+4
   assert reg(UC_M68K_REG_D0)==(7 if failure=='none' else 20)
   assert [reg(r) for r in saved]==[0xabc000+i for i in range(len(saved))]
   assert current[0]==456
   assert ((EXEC,-378) in calls)==(not cli)
   assert ((DOS,-156) in calls)==(failure=='none')
   cases.append(dict(cli=cli,failure=failure,passed=True))
 reports.append(dict(backend=mode,sha256=hashlib.sha256((R/f'build/VirtualKarting-{mode}').read_bytes()).hexdigest(),cases=cases))
(R/'analysis/runtime-launcher-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('AGA/RTG launcher: CLI, WBStartup, error cleanup and register preservation PASS')
