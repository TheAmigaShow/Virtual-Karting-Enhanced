from pathlib import Path
import statistics as st,struct,sys
def read(names):
 out={}
 for name in names:
  b=Path('bench08/'+name+'.bin').read_bytes()
  hz,=struct.unpack_from('>I',b)
  assert hz>0
  for pose,rep,mode,p,c in struct.iter_unpack('>5I',b[4:]):
   if rep<2:continue
   out.setdefault((pose,mode),[]).append([v*1000/hz for v in (p,c,p+c)])
 return {k:tuple(map(st.median,zip(*r))) for k,r in out.items()}
if __name__=='__main__':
 d=read(sys.argv[1:])
 for p in range(4):
  for i in [0,1,2,3,4,5]:
   a,b,c=d[p,i]
   old=d[p,0 if i<2 else 2][-1]
   print(p,i,*(f'{v:6.3f}' for v in (a,b,c)),f'{100*(1-c/old):5.1f}%')
