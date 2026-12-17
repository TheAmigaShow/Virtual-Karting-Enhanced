"""Replay all five driver streams using VK2's own 68k decoder."""
from scenery import *
def replay(track,bank,steps):
 data=sorted(root.rglob('O?'+bank))[track].read_bytes()
 u,b=load_hunks(root/'VK2')
 offsets=struct.unpack_from('>5I',data)
 sizes=struct.unpack_from('>5I',data,20)
 assert all(n>=14 and (n-14)%4==0 and o+n+40<=len(data) for o,n in zip(offsets,sizes))
 u.mem_write(b[8],struct.pack('>5I',*(b[8]+40+o for o in offsets))+data[20:])
 u.reg_write(UC_M68K_REG_SR,0x2000)
 history=[]
 for k in range(steps):
  u.reg_write(UC_M68K_REG_A7,0x3f0000)
  u.mem_write(0x3f0000,struct.pack('>I',0x3f1000))
  u.emu_start(b[17]+0x112,0x3f1000,count=2000)
  assert u.reg_read(UC_M68K_REG_PC)==0x3f1000
  history.append([bytes(u.mem_read(b[0]+0x1479a+64*j,64)) for j in range(5)])
  for j,record in enumerate(history[-1]):
   if k==0:assert record[8:16]==data[40+offsets[j]:48+offsets[j]]
 return history
def pose(record):
 typ,a,x,y=struct.unpack_from('>4i',record)
 assert typ==11
 return 256+x/2**20,512-y/2**20,(a>>16)%1024
def group(history,t,gap=6):
 return [history[t+gap*(4-j)][j] for j in range(5)]
if __name__=='__main__':
 h=replay(1,'H',300)
 for t in (0,10,30,60,200):
  print(t,[tuple(round(k) for k in pose(z)) for z in group(h,t)])
 d,c,r=trace(1,46,429,0,rivals=group(h,0))
 print(c[-10:]);print([v[2:20] for v,p in d[-5:]])
