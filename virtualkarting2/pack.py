from rivals import *
from frame import terrain
def render(cam,drivers):
 d,c,r=trace(*cam,rivals=drivers)
 assert composite(d,1,b'\xaa'*16000)==r
 buf=composite(d,2,terrain(cam,2))
 return b''.join(buf[j:j+320] for j in reversed(range(0,len(buf),320)))
if __name__=='__main__':
 h=replay(1,'H',120)
 with open('pack.raw','wb') as f:
  for i in (0,10,23,40):
   f.write(render((1,41,407-i*2.78,0),group(h,i,4)))
