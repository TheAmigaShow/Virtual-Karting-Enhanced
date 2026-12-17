"""Emit relocatable initialized race-state hunks for the native experimental loop."""
import json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_030
import trace_winuae_frame as g
R=g.R
ranges=[(0x2008,0xd6190,'snapshot_chip'),(g.base,0x10000000,'snapshot_fast')]
meta=json.loads((R/'analysis/unpacked.json').read_text())
def expression(value):
 for start,end,label in ranges:
  if start<=value<end:return f'{label}+${value-start:x}'
 return None
patches={}
for n,base in g.bases.items():
 for group in meta[n]['relocations']:
  for off in group['offsets']:
   address=base+off;value=struct.unpack('>I',g.u.mem_read(address,4))[0];expr=expression(value)
   if expr:patches[address]=(4,'dc.l '+expr)
for address in json.loads((R/'analysis/snapshot-dynamic-relocations.json').read_text()):
 address=int(address,16);value=struct.unpack('>I',g.u.mem_read(address,4))[0]
 assert expression(value)
 patches[address]=(4,'dc.l '+expression(value))
hw_nops=[]
md=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_030)
for h in json.loads((R/'analysis/relocated-hardware-audit.json').read_text()):
 address=int(h['address'],16);pc=g.base+int(h['pc'],16)-0x600000
 if address==4:
  ins=next(md.disasm(bytes(g.u.mem_read(pc,16)),pc))
  assert ins.mnemonic=='move.l' and ins.op_str.endswith('$4.w')
  hw_nops.append((pc,ins.size))
  continue
 ins=next(md.disasm(bytes(g.u.mem_read(pc,16)),pc))
 assert bytes(ins.bytes).endswith(struct.pack('>I',address)), (hex(pc),ins.op_str)
 assert 0xdff000<=address<0xe00000
 patches[pc+ins.size-4]=(4,f'dc.l live_hardware+${address-0xdff000:x}')
# Additional audio/DMA destinations observed in the longer steering audit.
for off,address in [(0x8b12,0xdff0c0),(0x8b20,0xdff0c4),(0x8b42,0xdff096),(0x8b48,0xdff09c),(0x8b52,0xdff09a),(0x91fa,0xdff0c0),(0x9208,0xdff0c4),(0x922a,0xdff096),(0x9230,0xdff09c),(0x923a,0xdff09a)]:
 pc=g.base+off;ins=next(md.disasm(bytes(g.u.mem_read(pc,16)),pc))
 assert bytes(ins.bytes).endswith(struct.pack('>I',address))
 patches[pc+ins.size-4]=(4,f'dc.l live_hardware+${address-0xdff000:x}')
# Audit all direct custom-register operands in callable race code, including
# stopped engine, off-track, alternate opponent and best-lap branches.
md.skipdata=True
for begin,end in [(0x87f2,0x93d0),(0x97f4,0x9e00),(0xc164,0xc240),(0x11bca,0x12124)]:
 for ins in md.disasm(bytes(g.u.mem_read(g.base+begin,end-begin)),g.base+begin):
  if ins.mnemonic not in ['move.l','move.w','lea.l']:continue
  if len(ins.bytes)<6:continue
  address=struct.unpack('>I',bytes(ins.bytes[-4:]))[0]
  if 0xdff000<=address<0xe00000:
   patches[ins.address+ins.size-4]=(4,f'dc.l live_hardware+${address-0xdff000:x}')
md.skipdata=False
def replace(address,length,asm):
 for p in list(patches):
  if address<=p<address+length:del patches[p]
 patches[address]=(length,asm)
replace(g.base+0xb8a6,6,'dc.w $4ef9\n        dc.l snapshot_main+$b8d6')
for pc,size in hw_nops:replace(pc,size,'dc.w '+','.join(['$4e71']*(size//2)))
# Callable fresh-race stages stop before legacy hardware/display operations.
for begin in [0x6f52,0x70a4,0x7120,0x57a4]:
 replace(g.base+begin,6,'dc.w $4ef9\n        dc.l snapshot_main+$5242')
# The new affine renderer clears its own borders; old buffer clears are unused.
for begin,end in [(0xcd4a,0xcdac),(0xe720,0xe782),(0xe9da,0xea3c)]:
 replace(g.base+begin,6,f'dc.w $4ef9\n        dc.l snapshot_main+${end:x}')
replace(g.base+0xcca2,6,'dc.w $4ef9\n        dc.l live_affine_narrow')
replace(g.base+0xe678,6,'dc.w $4ef9\n        dc.l live_affine_crop')
replace(g.base+0xe94e,6,'dc.w $4ef9\n        dc.l live_affine_crop_narrow')
replace(g.base+0xcaa0,6,'dc.w $4ef9\n        dc.l live_affine_ready')
replace(g.base+0xc248,6,'dc.w $4ef9\n        dc.l live_background')
replace(g.base+0xc80c,6,'dc.w $4ef9\n        dc.l snapshot_main+$c950')
replace(g.base+0x123ac,6,'dc.w $4ef9\n        dc.l live_collect_object')
replace(g.base+0x923a,6,"ifd NATIVE_SESSION\n        dc.w $4ef9\n        dc.l native_audio_effect\n        else\n        move.w d2,live_hardware+$9a\n        endif")
replace(g.base+0x8b52,6,"ifd NATIVE_SESSION\n        dc.w $4ef9\n        dc.l native_audio_best_lap\n        else\n        move.w d3,live_hardware+$9a\n        endif")
replace(g.base+0x9ad2,6,"ifd NATIVE_SESSION\n        dc.w $4ef9\n        dc.l native_audio_off_track\n        else\n        move.w d2,live_hardware+$9a\n        endif")
lines=['; Generated from the user-supplied race state; no ROM or startup code.', '        section live_state,data']
for start,end,label in ranges:
 path=R/f'build/{label}.bin';path.write_bytes(bytes(g.u.mem_read(start,end-start)))
 lines += [label+':'];cursor=start
 for p,(size,asm) in sorted(patches.items()):
  if not start<=p<end:continue
  assert p>=cursor
  if p>cursor:lines.append(f"        incbin 'build/{label}.bin',{cursor-start},{p-cursor}")
  lines.append('        '+asm);cursor=p+size
 if cursor<end:lines.append(f"        incbin 'build/{label}.bin',{cursor-start},{end-cursor}")
 lines.append(label+'_end:')
 lines.append('        even')
lines += ['snapshot_main equ snapshot_fast']
for n,address in g.bases.items():lines.append(f'snapshot_h{n} equ '+expression(address))
(R/'build/live_snapshot.i').write_text('\n'.join(lines)+'\n')
print('Prepared relocatable state with',len(patches),'relocation/patch sites')
