import sys,struct,statistics as st
from pathlib import Path
def read(name):
 b=Path('bench07/'+name+'.bin').read_bytes()
 hz,=struct.unpack_from('>I',b);p=4;out={}
 while p<len(b):
  w,h,f,low,n=struct.unpack_from('>5I',b,p);p+=20
  times=[struct.unpack_from('>4I',b,p+16*i) for i in range(n)]
  out[w,h,f,low]=[round(st.median(row)*1000/hz,3) for row in zip(*times)];p+=16*n
 return out
if __name__=='__main__':
 allruns=[read(x) for x in sys.argv[1:]]
 for k,v in allruns[0].items():
  print(*k,*v,*[f'{r[k][-1]} ({100-100*r[k][-1]/v[-1]:.1f}%)' for r in allruns[1:]])
