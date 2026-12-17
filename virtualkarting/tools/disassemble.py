"""Exploratory listings, with relocation targets and selected verified entry points.
These listings are not reassemblable source; CODE hunks also contain embedded data.
"""
from pathlib import Path
import json,struct
from capstone import *
R=Path(__file__).resolve().parents[1];out=R/'analysis'
m=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020);m.skipdata=True
meta=json.loads((out/'unpacked.json').read_text())
regions={0:[(0xc7e4,0xc960),(0xe50c,0xe720)],22:[(0,0x78),(0x15e,0x1ca)]}
for h in meta:
 idx=h['index'];b=(out/f'unpacked.hunk{idx:02}.bin').read_bytes()
 rel={x:g['target'] for g in h['relocations'] for x in g['offsets']}
 def lines(start,end):
  for i in m.disasm(b[start:end],start):
   refs=[f'operand +{x-i.address}: hunk{rel[x]:02}+${struct.unpack_from(">I",b,x)[0]:x}' for x in range(i.address,i.address+i.size) if x in rel]
   yield f'{i.address:08x}: {i.bytes.hex():24} {i.mnemonic:12} {i.op_str}'+(' ; '+', '.join(refs) if refs else '')
 if b:(out/f'unpacked.hunk{idx:02}.asm').write_text('; Exploratory linear listing: includes data decoded as instructions.\n'+'\n'.join(lines(0,len(b)))+'\n')
 if idx in regions:
  (out/f'focus.hunk{idx:02}.asm').write_text('\n\n'.join(f'; Hunk {idx}, verified region ${s:x}..${e:x}\n'+'\n'.join(lines(s,e)) for s,e in regions[idx])+'\n')
