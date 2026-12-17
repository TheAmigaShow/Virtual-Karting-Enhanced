"""Run compiled target code, comparing actual atlas and composition to host code."""
from pathlib import Path
import ctypes as C,struct,json
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
u,b=load_hunks(R/'build/rtg_player.hunk',memory_size=0x1000000)
make,layout,prepare,blit=struct.unpack('>4I',u.mem_read(b[0],16))
def call(fn,args):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xf00000)
 u.mem_write(0xf00000,struct.pack('>'+str(len(args)+1)+'I',0xf10000,*[v&0xffffffff for v in args]))
 u.emu_start(fn,0xf10000,count=150000000)
 assert u.reg_read(UC_M68K_REG_PC)==0xf10000
 return u.reg_read(UC_M68K_REG_D0)
raw=(R/'build/snapshot_chip.bin').read_bytes()[0x22f60:0x22f60+0x94c0];u.mem_write(0x200000,raw)
lib=C.CDLL(str(R/'build/rtg_player_host.so'));U=C.c_ubyte
reports=[]
for w,h in [(320,200),(320,240),(320,256),(854,480)]:
 assert call(make,[0x100000,w,h])==1
 size=call(layout,[0x100000,0x101000]);a=bytes(u.mem_read(0x101000,184))
 u.mem_write(0x300000+size,b'\xa5'*32)
 call(prepare,[0x101000,0x300000,0x200000])
 expected=(U*size)();ha=(C.c_uint32*46)(*struct.unpack('>46I',a));src=(U*len(raw)).from_buffer_copy(raw)
 lib.rtg_player_prepare(ha,expected,src)
 assert bytes(u.mem_read(0x300000,size))==bytes(expected)
 assert bytes(u.mem_read(0x300000+size,32))==b'\xa5'*32
 p=bytes(u.mem_read(0x100000,44));framebytes=struct.unpack_from('>I',p,12)[0]
 lut=bytes([0]+[i*17 for i in range(1,16)]);u.mem_write(0x102000,lut)
 for x,y in [(64,158),(-20,-8),(310,190)]:
  u.mem_write(0x600000,bytes([119])*(framebytes+32))
  call(blit,[0x100000,0x600000,0x101000,0x300000,0x102000,0,4,x,y,1])
  out=(U*framebytes)(*([119]*framebytes));hp=(C.c_uint32*11)(*struct.unpack('>11I',p));hlut=(U*16).from_buffer_copy(lut)
  lib.rtg_player_blit(hp,out,ha,expected,hlut,0,4,x,y,1)
  assert bytes(u.mem_read(0x600000,framebytes))==bytes(out)
  assert bytes(u.mem_read(0x600000+framebytes,32))==bytes([119])*32
 reports.append(dict(width=w,height=h,target_atlas_exact=True,target_clipped_blit_exact=True))
(R/'analysis/rtg-player-68030-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('68030 player atlas and clipped blits match verified host output')
