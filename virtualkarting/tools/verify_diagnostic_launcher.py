"""CPU checks for the post-unpack trampoline and stack-free timing guard.
Does not claim the DOS launcher completes a race under AROS.
"""
from pathlib import Path
import struct,json
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1]
u,bases=load_hunks(R/'build/VK-Diagnostic-Launcher')
code=bytes(u.mem_read(bases[0],4096));offset=code.index(bytes.fromhex('41ec632c'))
MAIN=0x200000;STACK=0x300000;EXEC=0x90000
u.mem_write(MAIN,bytes(0x13000));u.mem_write(4,struct.pack('>I',EXEC));u.mem_write(EXEC-636,bytes.fromhex('4e75'))
registers=[UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A5,UC_M68K_REG_A6]
values=[0x12340000+i for i in range(14)]
u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK);u.reg_write(UC_M68K_REG_A4,MAIN)
u.mem_write(STACK,struct.pack('>14I',*values));u.emu_start(bases[0]+offset,MAIN,count=1000)
assert u.reg_read(UC_M68K_REG_PC)==MAIN
assert [u.reg_read(r) for r in registers]==values
assert u.reg_read(UC_M68K_REG_A7)==STACK+56
assert u.reg_read(UC_M68K_REG_A4)==MAIN
assert bytes(u.mem_read(MAIN+0x6320,2))==bytes.fromhex('4ef9')
for byte in range(256):
 u.reg_write(UC_M68K_REG_A7,0xdff1c9) # deliberately outside mapped RAM
 u.reg_write(UC_M68K_REG_D0,0xabcdef00|byte)
 before={r:u.reg_read(r) for r in registers[1:]+[UC_M68K_REG_A4]}
 u.emu_start(MAIN+0x6320,MAIN+0x632c,count=100)
 assert u.reg_read(UC_M68K_REG_PC)==MAIN+0x632c
 assert u.reg_read(UC_M68K_REG_D0)==(byte if 1<=byte<=8 else 1)
 assert all(u.reg_read(r)==v for r,v in before.items())
 assert u.reg_read(UC_M68K_REG_A7)==0xdff1c9
result={'guard_inputs':256,'valid_1_to_8_ticks':'preserved','zero_negative_or_over_8':'one tick','hardware_stack_pointer':'untouched','unpack_register_restore':'exact','native_launch':'not yet verified'}
(R/'analysis/diagnostic-launcher-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
