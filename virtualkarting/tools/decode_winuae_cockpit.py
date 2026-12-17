"""Decode saved cockpit sprite payloads independently of emulator DMA timing.
Values are read from the captured Copper program, including direct SPRxPOS/CTL
writes: the cockpit buffers contain pixels, not ordinary sprite-list headers.
"""
from pathlib import Path
import struct,json
R=Path(__file__).resolve().parents[1];S=R/'analysis/winuae-state';ram=(S/'CRAM.bin').read_bytes();chip=(S/'CHIP.bin').read_bytes()
cop2=struct.unpack_from('>I',chip,0x88)[0];regs={};changes=[];line=0
for p in range(cop2,cop2+0x2000,4):
 a,v=struct.unpack_from('>HH',ram,p)
 if (a,v)==(0xffff,0xfffe):break
 if a&1:line=a>>8
 else:
  regs[a]=v
  if a==0x1fc:changes.append({'line':line,'value':hex(v)})
starts=[]
for n in range(4):
 pos,ctl=regs[0x140+n*8],regs[0x142+n*8]
 starts.append(dict(channel=n,pointer=(regs[0x120+n*4]<<16)|regs[0x122+n*4],x=((pos&255)<<1)|(ctl&1),y=(pos>>8)|((ctl&4)<<6),end=(ctl>>8)|((ctl&2)<<7),attached=bool(ctl&128)))
left=min(s['x'] for s in starts);top=min(s['y'] for s in starts);bottom=max(s['end'] for s in starts);width=max(s['x']+64 for s in starts)-left
pixels=[0x202020]*(width*(bottom-top));palette=[]
for n in range(16,32):
 v=regs[0x180+n*2];palette.append((((v>>8)&15)*17<<16)|(((v>>4)&15)*17<<8)|((v&15)*17))
for pair in (0,2):
 even,odd=starts[pair:pair+2];assert odd['attached'] and even['x']==odd['x'] and even['y']==odd['y']
 for row in range(even['end']-even['y']):
  words=[]
  for s in (even,odd):
   p=s['pointer']+row*16;words.extend([int.from_bytes(ram[p:p+8],'big'),int.from_bytes(ram[p+8:p+16],'big')])
  for x in range(64):
   index=sum(((word>>(63-x))&1)<<plane for plane,word in enumerate(words))
   if index:pixels[(even['y']+row-top)*width+even['x']+x-left]=palette[index]
(R/'analysis/winuae-cockpit.ppm').write_bytes(f'P6\n{width} {bottom-top}\n255\n'.encode()+b''.join(v.to_bytes(3,'big') for v in pixels))
report={'sprites':starts,'width':width,'height':bottom-top,'fmode_changes':changes,'interpretation':'Static sprite payload reconstruction; excludes DMA timing and mid-line hardware behaviour.'}
(R/'analysis/winuae-cockpit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
