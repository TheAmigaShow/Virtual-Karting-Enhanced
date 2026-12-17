"""Import freestanding m68k ELF32 code/data into the existing vasm Hunk build.
No linked addresses or Linux runtime: preserve relocations as vasm expressions.
"""
from pathlib import Path
import struct,sys,re

def convert(source,dest):
 b=Path(source).read_bytes();assert b[:7]==b'\x7fELF\x01\x02\x01'
 eh=struct.unpack_from('>HHIIIIIHHHHHH',b,16)
 assert eh[0]==1 and eh[1]==4 # ET_REL / EM_68K
 shoff,entsize,count,shstr=eh[5],eh[10],eh[11],eh[12]
 sh=[struct.unpack_from('>10I',b,shoff+i*entsize) for i in range(count)]
 def data(s):return b[s[4]:s[4]+s[5]]
 def string(tab,off):return tab[off:tab.index(0,off)].decode()
 names=[string(data(sh[shstr]),s[0]) for s in sh]
 active=[i for i,s in enumerate(sh) if s[2]&2 and s[5]]
 labels={i:'rtgc_section_'+str(i) for i in active}
 symbols=[]
 for s in sh:
  if s[1]!=2:continue
  st=data(sh[s[6]])
  for off in range(s[4],s[4]+s[5],s[9]):
   name,value,size,info,other,section=struct.unpack_from('>IIIBBH',b,off)
   symbols.append((string(st,name),value,section))
 def expr(si,add=0):
  name,value,section=symbols[si]
  if section==0:
   assert name,si
   return name+(f'+({add})' if add else '')
  if section==0xfff1:return str(value+add)
  assert section in labels,(name,section,names[section])
  return labels[section]+f'+({value+add})'
 rels={i:{} for i in active}
 for s in sh:
  if s[1]!=4 or s[7] not in active:continue
  for off in range(s[4],s[4]+s[5],s[9]):
   at,info,add=struct.unpack_from('>IIi',b,off);typ=info&255
   assert typ in [1,2,4,5],(at,typ)
   size=4 if typ in [1,4] else 2
   val=expr(info>>8,add)+('-*' if typ in [4,5] else '')
   rels[s[7]][at]=(size,val)
 out=['; Generated from freestanding 68030 C. See elf_to_vasm.py.']
 for i in active:
  s=sh[i];kind='bss' if s[1]==8 else 'code' if s[2]&4 else 'data'
  out += [f'        section rtgc_{i},{kind}',f'        cnop 0,{max(4,s[8])}',labels[i]+':']
  if kind=='bss':out.append(f'        ds.b {s[5]}');continue
  raw=data(s);p=0
  while p<len(raw):
   if p in rels[i]:
    n,e=rels[i][p];out.append('        dc.'+('l' if n==4 else 'w')+' '+e);p+=n
   else:
    end=min(p+24,len(raw),min((x for x in rels[i] if x>p),default=len(raw)))
    out.append('        dc.b '+','.join(f'${v:02x}' for v in raw[p:end]));p=end
 for name,value,section in symbols:
  if section in active and re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',name):
   out.append(f'{name} equ {labels[section]}+{value}')
 Path(dest).write_text('\n'.join(out)+'\n')
 print(f'Imported {sum(sh[i][5] for i in active)} bytes, {sum(map(len,rels.values()))} relocations')
if __name__=='__main__':convert(*sys.argv[1:])
