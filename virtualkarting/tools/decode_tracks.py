"""Decode the three track resources using the game's own 68020 depacker."""
from pathlib import Path
import struct,json
from collections import Counter
from unicorn import *
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];OUT=R/'analysis';meta=json.loads((OUT/'unpacked.json').read_text())
source=(R/'original/VirtualKartingAGA/VK_DATA.bin').read_bytes()
report=[]
for idx,(offset,size) in enumerate([(0x6e758,0x17554),(0x87868,0x1d408),(0xa6e68,0x235f4)]):
 packed=bytearray(source[offset:offset+size]);assert len(packed)==size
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
 decoded=bytes(u.mem_read(dst,expected_size));(OUT/f'track{idx}.decoded.bin').write_bytes(decoded)
 counts=Counter(decoded[:0x80000]);item={'track':idx,'source_offset':offset,'packed_size':size,'decoded_size':expected_size,'texture_unique_bytes':sorted(counts),'texture_counts':dict(counts)};report.append(item)
 print(idx,hex(expected_size),len(counts),'texture values',counts.most_common(25))
(OUT/'tracks.json').write_text(json.dumps(report,indent=2)+'\n')
