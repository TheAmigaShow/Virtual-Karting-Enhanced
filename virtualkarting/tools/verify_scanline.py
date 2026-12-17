"""Exercise the original texture-sampling inner loop with synthetic input."""
from pathlib import Path
from unicorn import *
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1]
u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68020);u.mem_map(0,0x400000)
base=0x10000;texture=0x100000;dest=0x200000
u.mem_write(base,(R/'analysis/unpacked.hunk00.bin').read_bytes())
data=bytes((x*37+13)&255 for x in range(0x80000));u.mem_write(texture,data)
for reg,val in [(UC_M68K_REG_A0,dest),(UC_M68K_REG_A1,texture),(UC_M68K_REG_D0,300<<16),(UC_M68K_REG_D1,0),(UC_M68K_REG_D4,0x7fe00),(UC_M68K_REG_D6,0),(UC_M68K_REG_D7,1<<16)]:u.reg_write(reg,val)
writes=[]
u.hook_add(UC_HOOK_MEM_WRITE,lambda u,t,a,s,v,d:writes.append((a,s)),begin=dest,end=dest+1023)
u.emu_start(base+0xc8d4,base+0xc93a,count=10000)
assert u.reg_read(UC_M68K_REG_PC)==base+0xc93a
assert writes==[(dest+i,1) for i in range(160)]
assert bytes(u.mem_read(dest,160))==bytes(data[299-i] for i in range(160))
assert u.reg_read(UC_M68K_REG_A0)==dest-256
print('PASS: original loop samples 160 texture bytes, writes 160 contiguous destination bytes, then advances to previous 256-byte row.')
