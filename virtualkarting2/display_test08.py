"""Read the actual displayed AGA low-mode pixels from all eight planes."""
from unicorn.m68k_const import UC_M68K_REG_A0,UC_M68K_REG_A1
import struct
def pixels(u,base,call,mode,dst,k):
 if mode!='AGA' or k==1:
  return bytes(u.mem_read(dst,64000))
 code=bytes(u.mem_read(base,65536))
 c2p,=struct.unpack_from('>I',code,code.index(b'VKCP')+4)
 out=0x900000
 u.reg_write(UC_M68K_REG_A0,dst)
 u.reg_write(UC_M68K_REG_A1,out)
 call(c2p)
 planes=u.mem_read(out,64000)
 return bytes(sum(((planes[p*8000+i]>>shift)&1)<<p for p in range(8))
              for i in range(8000) for shift in range(7,-1,-1))
