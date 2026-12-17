from capstone import *
from pathlib import Path
import sys
b=Path('h22').read_bytes();m=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020);m.skipdata=True
for r in sys.argv[1:]:
 a,n=[int(x,16) for x in r.split(':')]
 for i in m.disasm(b[a:a+n],a):print('%x'%i.address,i.mnemonic,i.op_str)
