"""Compare direct mapped sky rows against the original unrolled 68030 routine."""
import json,struct,random
from pathlib import Path
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
u,bases=load_hunks(R/'build/sky_direct.hunk');entry=struct.unpack('>I',u.mem_read(bases[0],4))[0]
u.mem_write(0x100000,(R/'analysis/unpacked.hunk00.bin').read_bytes())
rng=random.Random(1059)
texture=rng.randbytes(72*640+256);lut=rng.randbytes(256)
u.mem_write(0x180000,texture);u.mem_write(0x170000,lut)
for heading in range(1024):
 row=heading%71;src=0x180000+row*640+(heading+1)//2
 u.reg_write(UC_M68K_REG_A0,0x190000);u.reg_write(UC_M68K_REG_A1,src+63)
 u.emu_start(0x10c2ea,0x10c3c4,count=1000)
 assert u.reg_read(UC_M68K_REG_PC)==0x10c3c4
 expected=b''.join(bytes([lut[p]])*2 for p in u.mem_read(0x190000,160))
 u.mem_write(0x19fff0,b'G'*352)
 for reg,value in [(UC_M68K_REG_SR,0x2000),(UC_M68K_REG_A0,src),(UC_M68K_REG_A1,0x1a0000),(UC_M68K_REG_A2,0x170000),(UC_M68K_REG_A7,0x3f0000)]:u.reg_write(reg,value)
 u.mem_write(0x3f0000,struct.pack('>I',0x3f1000))
 u.emu_start(entry,0x3f1000,count=2000)
 assert u.reg_read(UC_M68K_REG_PC)==0x3f1000
 assert bytes(u.mem_read(0x1a0000,320))==expected,heading
 assert bytes(u.mem_read(0x19fff0,16))==b'G'*16
 assert bytes(u.mem_read(0x1a0140,16))==b'G'*16
report=dict(cases=1024,headings='0..1023',source_rows='0..70',palette='random non-identity with collisions',pixels='exact original sampling, mapped and doubled',destination_guards='intact',scope='standalone row prototype; not yet integrated into native builds')
(R/'analysis/sky-direct-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
