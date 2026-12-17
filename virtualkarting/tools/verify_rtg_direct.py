from pathlib import Path
import struct,json
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1];reports=[]
for backend,bad in [('cgx',None),('p96',None),('both',None),('cgx','format'),('p96','format'),('cgx','pitch'),('cgx','native_pitch'),('none',None)]:
 u,b=load_hunks(R/'build/rtg_direct.hunk',memory_size=0x1000000)
 (op,begin,end,present,snapshot,close,surface,layout,width,height,legacy,intbase,gfxbase,screen,phase,ready,status,backfield,frames,enabled,rendered,config,affine,framebuffer,chunky)=struct.unpack('>25I',u.mem_read(b[0],100))
 E,I,G,C,P=0xe10000,0xe20000,0xe30000,0xe40000,0xe50000
 calls=[];locked=[False];queue=[];allocated=[];flips=[0]
 def put(a,v):u.mem_write(a,struct.pack('>I',v&0xffffffff))
 def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
 def reg(r):return u.reg_read(r)
 def out(v):u.reg_write(UC_M68K_REG_D0,v)
 def hook(u,pc,size,data):
  a0,a1,d0=reg(UC_M68K_REG_A0),reg(UC_M68K_REG_A1),reg(UC_M68K_REG_D0)
  calls.append(pc)
  if pc==E-552:
   name=bytes(u.mem_read(a1,64)).split(b'\0')[0].lower();out(P if backend in ['p96','both'] and b'picasso' in name else C if backend in ['cgx','both'] and b'cyber' in name else 0)
  elif pc==E-666:out(0x303000)
  elif pc in [E-414,E-672]:assert not locked[0] and not queue
  elif pc==I-768:
   sb=0x300000 if d0==1 else 0x300010;allocated.append(sb);put(sb,0x302000+(sb-0x300000)*16);put(sb+4,0x301000+(sb-0x300000)*16);out(sb)
  elif pc==I-774:assert not locked[0] and not queue;allocated.remove(a1)
  elif pc==P-42:assert not locked[0];out({0:320,1:200,8:0 if backend=='both' else 1}[d0])
  elif pc in [P-48,C-168]:
   assert not locked[0];locked[0]=True;address=0x400000 if a0==0x302000 else 0x420000
   if pc==P-48:
    assert d0==12;put(a1,address);u.mem_write(a1+4,struct.pack('>HHI',320,0,2 if bad=='format' else 1));out(0x55)
   else:
    values={1:320,2:200,3:8,4:1 if bad=='format' else 0,5:1,6:336 if bad in ['pitch','native_pitch'] else 320,7:address}
    for j in range(7):tag,target=struct.unpack('>2I',u.mem_read(a1+j*8,8));put(target,values[tag&255])
    out(a0)
  elif pc in [P-54,C-174]:assert locked[0];locked[0]=False
  elif pc==I-780:
   assert not locked[0] and not queue
   info=rd(a1+4);assert rd(info+22)==rd(info+54)==0x303000
   queue.extend([info+8,info+40]);flips[0]+=1;out(1)
  elif pc==E-384:assert queue and not locked[0];out(queue[0])
  elif pc==E-372:out(queue.pop(0) if queue else 0)
  elif pc in [G-270,G-882]:assert not locked[0]
  else:raise AssertionError(hex(pc))
  sp=reg(UC_M68K_REG_A7);u.reg_write(UC_M68K_REG_PC,rd(sp));u.reg_write(UC_M68K_REG_A7,sp+4)
 for base,offsets in [(E,[552,666,414,672,384,372]),(I,[768,774,780]),(G,[270,882]),(P,[42,48,54]),(C,[168,174])]:
  for off in offsets:u.hook_add(UC_HOOK_CODE,hook,begin=base-off,end=base-off)
 for a,v in [(4,E),(intbase,I),(gfxbase,G),(screen,0x310000),(surface,0x500000),(layout+8,320),(width,320),(height,200),(phase,3)]:put(a,v)
 u.mem_write(legacy,b'\0' if bad=='native_pitch' else b'\xff');u.mem_write(ready,b'\xff')
 def call(fn):
  u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xf00000);put(0xf00000,0xf10000)
  u.emu_start(fn,0xf10000,count=3000000);assert reg(UC_M68K_REG_PC)==0xf10000
  return reg(UC_M68K_REG_D0)
 call(op);success=backend!='none' and bad in [None,'native_pitch']
 assert bool(u.mem_read(enabled,1)[0])==success
 if success:
  for value in [7,23,41]:
   assert call(begin)==1;dst=rd(surface);assert dst in [0x400000,0x420000]
   assert rd(config+16)==rd(affine+28)==dst;u.mem_write(dst,bytes([value])*(336*200 if bad=='native_pitch' else 64000))
   call(end);assert not locked[0] and rd(surface)==0x500000
   assert call(present)==1 and not queue
  call(snapshot);assert bytes(u.mem_read(0x500000,64000))==bytes([41])*64000
 call(close);call(close);assert not locked[0] and not queue and not allocated
 reports.append(dict(backend=backend,reject=bad,enabled=success,flips=flips[0],clean_exit=True))
(R/'analysis/rtg-direct-api-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('Direct bitmap APIs: CGX/P96, rejection, locking, buffer replies, snapshot and repeated cleanup PASS')
