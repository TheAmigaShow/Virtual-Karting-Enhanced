"""Check the linked games, catching accidental includes of non-prototype code."""
from pathlib import Path
import struct,json,hashlib
from cpu_hunks import load_hunks
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1];reports=[]
for name in ['VK-Mipmap-AGA','VK-Mipmap-RTG','VK-Mipmap-RTG-Test-200','VK-Mipmap-RTG-Test-256']:
 u,bases=load_hunks(R/'build'/name,memory_size=0x4000000)
 tags=[]
 for b in bases:
  data=bytes(u.mem_read(b,4096));at=data.find(b'VKMP')
  if at>=0:tags.append(b+at)
 assert len(tags)==1,(name,tags)
 notice=[]
 for b in bases:
  data=bytes(u.mem_read(b,4096));at=data.find(b'VKMT')
  if at>=0:notice.append(b+at)
 assert len(notice)==1
 timer,notice_fn,target,layout,width,height,legacy,phase,handler,tabdata=struct.unpack('>10I',u.mem_read(notice[0]+4,40))
 enabled,inp,full,low,tex,fly,cached=struct.unpack('>7I',u.mem_read(tags[0]+4,28))
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def call(fn,args=[]):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0x3f00000);put(0x3f00000,0x3f10000)
  for i,v in enumerate(args):put(0x3f00004+4*i,v)
  u.emu_start(fn,0x3f10000,count=3000000);assert u.reg_read(UC_M68K_REG_PC)==0x3f10000
 def key(code):
  u.mem_write(0x3300000,struct.pack('>IBBH',0,1,0,code));u.reg_write(UC_M68K_REG_A0,0x3300000);u.reg_write(UC_M68K_REG_A1,tabdata);call(handler)
 assert u.mem_read(enabled,1)==b'\1'
 key(0x57);assert u.mem_read(enabled,1)==b'\0',(name,'F8 inactive in actual linked game')
 key(0x57);assert u.mem_read(enabled,1)==b'\0'
 key(0xd7);key(0x57);assert u.mem_read(enabled,1)==b'\1';key(0xd7)
 key(0x24);assert u.mem_read(enabled,1)==b'\0' and bytes(u.mem_read(timer,2))==b'\0d'
 key(0xa4);key(0x24);assert u.mem_read(enabled,1)==b'\1';key(0xa4)
 put(tex,0x3000000);u.mem_write(fly,b'\0');u.mem_write(0x3000000,bytes([0x16])*131072+bytes([0x31])*32768);u.mem_write(0x3200000,bytes([0x77])*524288)
 for setting,value in [(1,0x31),(0,0x77)]:
  if setting==0:key(0x57)
  u.mem_write(0x3100000,bytes([0xa5])*640)
  if cached:
   call(cached,[0x3100000,0x3200000,0,0,0,0x40000,0,1,320,320])
  else:
   for reg,v in [(UC_M68K_REG_A0,0x3100000),(UC_M68K_REG_A1,0x3200000),(UC_M68K_REG_D0,0),(UC_M68K_REG_D1,0),(UC_M68K_REG_D6,0),(UC_M68K_REG_D7,0x80000)]:u.reg_write(reg,v)
   call(full)
  assert bytes(u.mem_read(0x3100000,320))==bytes([value])*320,(name,setting,'linked span did not select expected texture')
 # Notice must touch only its rectangle; idle and menu cases are no-ops.
 put(phase,3);u.mem_write(fly,b'\0')
 for setting in [0,1]:
  u.mem_write(enabled,bytes([setting]));u.mem_write(timer,b'\0\1')
  if cached:
   put(legacy,0);put(width,854);put(height,480);put(layout+8,864);put(target,0x3100000)
   expected=bytearray([165])*(864*480);notice_pixels=(R/f'work/mipmap/notice-{["off","on"][setting]}2.bin').read_bytes()
   for y in range(18):expected[(480-18-4+y)*864+(854-256)//2:(480-18-4+y)*864+(854-256)//2+256]=notice_pixels[y*256:(y+1)*256]
  else:
   put(target,0x3100000);expected=bytearray([165])*64000;notice_pixels=(R/f'work/mipmap/notice-{["off","on"][setting]}_planar.bin').read_bytes()
   for plane in range(8):
    for y in range(9):expected[plane*8000+(187+y)*40+12:plane*8000+(187+y)*40+28]=notice_pixels[plane*144+y*16:plane*144+(y+1)*16]
  u.mem_write(0x3100000,bytes([165])*len(expected));call(notice_fn)
  assert bytes(u.mem_read(0x3100000,len(expected)))==expected and bytes(u.mem_read(timer,2))==b'\0\0'
  u.mem_write(0x3100000,bytes([165])*len(expected));call(notice_fn);assert bytes(u.mem_read(0x3100000,len(expected)))==bytes([165])*len(expected)
 reports.append({'build':name,'sha256':hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),'linked_F8_handler_verified':True,'linked_ground_dispatch_verified':True,'full_input_chain_F8_and_G':True,'notice_pixels_and_expiry_verified':True})
(R/'analysis/mipmap-linked-verification.json').write_text(json.dumps(reports,indent=2)+'\n');print('All four linked games: actual F8 press/repeat/release and actual ground on/off dispatch PASS')
