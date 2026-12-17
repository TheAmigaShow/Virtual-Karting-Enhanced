from scenery import *
import json
curve=json.loads(Path('../virtualkarting/analysis/sky-sampling-map.json').read_text())['offsets']
def signed(x):return (x+2**31)%2**32-2**31
def terrain(cam,s,horizon=0,height=7000,filter_mode=0):
 track,X,Y,a=cam
 tex=Path(f'track{track}.decoded.bin').read_bytes()
 if filter_mode:
  from overlays import tracklut
  inverse=bytes(tracklut.index(i) if i in tracklut else 0 for i in range(256))
  mip=Path(f'build/track{track}.mips').read_bytes().translate(inverse)
 def sample(index):
  if not level:return tex[index]
  return mip[(0,131072,163840,172032)[level-1]+((index//512)>>level)*(512>>level)+((index%512)>>level)]
 trig=struct.unpack_from
 t=[trig('>i',Path('h16').read_bytes(),k*4096+a*4)[0] for k in range(4)]
 x,y=int((X-256)*1048576),int((512-Y)*1048576)
 buf=bytearray()
 for row in range(100*s):
  if row>=(49+horizon)*s:
   sky=524288+(40+2*(99+horizon-row//s))*640+(a+1)//2
   buf.extend(tex[sky+curve[i//s]] for i in range(160*s))
   continue
  q=-(height*s//((49+horizon)*s-row))
  dy,dx=signed(t[0]*q)>>11,signed(t[1]*q)>>4
  sx=signed(-(signed(t[2]*q-x-0x10000000)>>4))
  sy=signed(t[3]*q-y+0x20100000)>>11
  footprint=max(abs(dx),abs(dy)*128)//s
  level=sum(footprint>=v for v in ((),(65536,131072),(43691,87382,174763,349526))[filter_mode])
  for i in range(160):
   sx,sy=signed(sx-dx),signed(sy-dy)
   buf.append(sample(((sy&0x7fe00)+(sx>>16))&0x7ffff))
   if s==2:buf.append(sample(((signed(sy-(dy>>1))&0x7fe00)+(signed(sx-(dx>>1))>>16))&0x7ffff))
 return buf
def frame(cam):
 d,c,r=trace(*cam)
 for s in (1,2):
  bg=terrain(cam,s)
  buf=composite(d,s,bg)
  if s==1:print(cam,len(d),sum(a!=b for a,b in zip(composite(d,1,b'\xaa'*16000),r)))
  Path(f'frame{s}.raw').write_bytes(b''.join(buf[j:j+s*160] for j in reversed(range(0,len(buf),s*160))))
if __name__=='__main__':frame((1,38,680,0))
