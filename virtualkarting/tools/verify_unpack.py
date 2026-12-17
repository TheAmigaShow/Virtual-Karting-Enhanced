"""Run supplied WHDLoad unpacker under a 68020 CPU emulator; compare output."""
from pathlib import Path
from unicorn import *
from unicorn.m68k_const import *
import struct
R=Path(__file__).resolve().parents[1]
b=(R/'original/VirtualKartingAGA/VK').read_bytes()
slave=(R/'analysis/VirtualKartingAGA.Slave.hunk0.bin').read_bytes()
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
u.mem_map(0,0x1000000)
BASE=0x10000;EXTRA=0x200000;RES=0x100000;STOP=0x80000
u.mem_write(BASE,slave);u.mem_write(BASE+0x20,struct.pack('>I',EXTRA));u.mem_write(BASE+0x97c,struct.pack('>I',RES))
u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xf00000);u.mem_write(0xf00000,struct.pack('>I',STOP));u.reg_write(UC_M68K_REG_A6,EXTRA)
def hook(u,address,size,data):
 if address==BASE+0x930:raise RuntimeError('Original unpacker rejected stream')
 if address in [RES+0x24,RES+0x4c]:
  if address==RES+0x24:u.reg_write(UC_M68K_REG_D0,len(b))
  else:
   n=u.reg_read(UC_M68K_REG_D0);offset=u.reg_read(UC_M68K_REG_D1);dest=u.reg_read(UC_M68K_REG_A1)
   u.mem_write(dest,b[offset:offset+n])
  sp=u.reg_read(UC_M68K_REG_A7);pc=struct.unpack('>I',u.mem_read(sp,4))[0];u.reg_write(UC_M68K_REG_A7,sp+4);u.reg_write(UC_M68K_REG_PC,pc)
u.hook_add(UC_HOOK_CODE,hook,begin=RES,end=RES+0x100)
u.hook_add(UC_HOOK_CODE,hook,begin=BASE+0x930,end=BASE+0x930)
try:u.emu_start(BASE+0x104,STOP,count=100000000)
except UcError as e:raise RuntimeError(f'{e}; PC={u.reg_read(UC_M68K_REG_PC):x}')
assert u.reg_read(UC_M68K_REG_PC)==STOP,'Instruction limit reached'
n=u.reg_read(UC_M68K_REG_D0);actual=bytes(u.mem_read(EXTRA,n));expected=(R/'analysis/VK.unpacked').read_bytes()
(R/'analysis/VK.unpacked.emulated').write_bytes(actual)
assert actual==expected, f'Difference: original={len(actual)}, python={len(expected)}, first offset={next((i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),None)}'
print(f'PASS: Python decoder matches original 68020 WHDLoad unpacker byte-for-byte ({n} bytes).')
