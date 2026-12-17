from pathlib import Path
import struct
from unicorn import *
from unicorn.m68k_const import *

def load_hunks(path, start=0x10000, memory_size=0x400000, slot_sizes=None):
 b=Path(path).read_bytes();p=0
 
 def word():
  nonlocal p
  v=struct.unpack_from('>I',b,p)[0];p+=4;return v
 assert word()==1011 and word()==0
 n,first,last=word(),word(),word();sizes=[(word()&0x3fffffff)*4 for _ in range(last-first+1)]
 bases=[];ptr=start
 if slot_sizes is not None:
  assert len(slot_sizes)==len(sizes) and all(a>=b for a,b in zip(slot_sizes,sizes))
 for s in sizes if slot_sizes is None else slot_sizes:bases.append(ptr);ptr=(ptr+s+4095)&~4095
 u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);u.ctl_set_cpu_model(UC_CPU_M68K_M68030);u.mem_map(0,memory_size)
 idx=0
 while p<len(b):
  tag=word()&0x3fffffff
  if tag in (1001,1002,1003):
   size=word()*4
   if tag!=1003:u.mem_write(bases[idx],b[p:p+size]);p+=size
  elif tag==1004:
   while (count:=word()):
    target=word()
    for _ in range(count):
     off=word();v=struct.unpack('>I',u.mem_read(bases[idx]+off,4))[0]
     u.mem_write(bases[idx]+off,struct.pack('>I',v+bases[target]))
  elif tag in (1015,1020): # executable DREL32/RELOC32SHORT: 16-bit groups
   while True:
    count=struct.unpack_from('>H',b,p)[0];p+=2
    if not count:break
    target=struct.unpack_from('>H',b,p)[0];p+=2
    for _ in range(count):
     off=struct.unpack_from('>H',b,p)[0];p+=2
     v=struct.unpack('>I',u.mem_read(bases[idx]+off,4))[0]
     u.mem_write(bases[idx]+off,struct.pack('>I',v+bases[target]))
   p=(p+3)&~3
  elif tag==1008:
   while (length:=word()):p+=length*4+4
  elif tag==1010:idx+=1
  else:raise ValueError(hex(tag))
 return u,bases
