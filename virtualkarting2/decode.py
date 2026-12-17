"""Decode the three track resources using the game's own 68020 depacker."""
from pathlib import Path
import struct,json
from collections import Counter
from unicorn import *
from unicorn.m68k_const import *
R=Path(__file__).resolve().parent;OUT=R.parent/'virtualkarting/analysis';meta=json.loads((OUT/'unpacked.json').read_text())
for idx,f in enumerate(sorted((R/'original').rglob('Track?'))):
 packed=bytearray(f.read_bytes());size=len(packed)
 expected_size=struct.unpack('>I',packed[-4:])[0]>>8
 struct.pack_into('>I',packed,0,size)
 u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68020);u.mem_map(0,0x800000)
 code=bytearray((OUT/'unpacked.hunk24.bin').read_bytes());base=0x10000;runtime=0x20000;src=0x100000;dst=0x300000;stop=0x80000
 for g in meta[24]['relocations']:
  assert g['target']==20
  for x in g['offsets']:struct.pack_into('>I',code,x,struct.unpack_from('>I',code,x)[0]+runtime)
 u.mem_write(base,bytes(code));u.mem_write(src,bytes(packed));u.mem_write(runtime+8,struct.pack('>I',0x90000));u.mem_write(0x90000,struct.pack('>I',stop))
 u.reg_write(UC_M68K_REG_A0,src);u.reg_write(UC_M68K_REG_A1,dst)
 u.emu_start(base+0x884,stop,count=100000000)
 assert u.reg_read(UC_M68K_REG_PC)==stop
 assert u.reg_read(UC_M68K_REG_A1)==dst
 decoded=bytes(u.mem_read(dst,expected_size));(R/f'track{idx}.decoded.bin').write_bytes(decoded)

 if idx<3:
  old=(OUT/f'track{idx}.decoded.bin').read_bytes()
  print(idx,len(decoded),sum(x!=y for x,y in zip(old[:524288],decoded)),old==decoded[:len(old)])
