"""Original NewIcons plus generated selected labels; standard planar fallback.
Format checked against AROS workbench/libs/icon/diskobjNIio.c.
"""
from pathlib import Path
import hashlib,json,struct,subprocess
R=Path(__file__).resolve().parents[1]
original=(R/'original/VirtualKarting2AGACD/VirtualKarting2AGACD.info').read_bytes()
def tooltypes(b):
 p=114
 n=struct.unpack_from('>I',b,p)[0];p+=4+n
 n=struct.unpack_from('>I',b,p)[0];p+=4;out=[]
 for _ in range(n//4-1):
  n=struct.unpack_from('>I',b,p)[0];p+=4;out.append(b[p:p+n-1]);p+=n
 assert p==len(b)
 return out
def decode(lines,bits,count):
 out=[]
 for line in lines:
  buf=nb=0
  for c in line:
   values=[c-32] if c<160 else [c-81] if c<209 else [0]*(c-208)
   for v in values:
    buf=buf<<7|v;nb+=7
    while nb>=bits:
     nb-=bits;out.append((buf>>nb)&((1<<bits)-1))
     if len(out)==count:return bytes(out)
 raise ValueError('truncated NewIcon')
def unpack(tt,state):
 lines=[s[4:] for s in tt if s.startswith(f'IM{state}='.encode())]
 h=lines[0][:5];w,ht=h[1]-33,h[2]-33;nc=(h[3]-33)*64+h[4]-33
 np=2 if nc>34 else 1
 return w,ht,decode([lines[0][5:]]+lines[1:np],8,nc*3),decode(lines[np:],(nc-1).bit_length(),w*ht)
def encode(values,bits):
 buf=nb=0;out=bytearray()
 for v in values:
  buf=buf<<bits|v;nb+=bits
  while nb>=7:
   nb-=7;c=(buf>>nb)&127;out.append(c+32 if c<80 else c+81)
 if nb:
  c=(buf<<(7-nb))&127;out.append(c+32 if c<80 else c+81)
 return bytes(out)
def ni_selected(pal,pixels):
 nc=len(pal)//3;bits=(nc-1).bit_length();prefix=b'IM2='
 lines=[prefix+bytes([66,153,129,33+(nc>>6),33+(nc&63)])+encode(pal,8)]
 step=(123*7//bits)//7*7
 lines += [prefix+encode(pixels[i:i+step],bits) for i in range(0,len(pixels),step)]
 assert all(len(x)<=127 for x in lines)
 return lines
fallback_palette=[(149,149,149),(0,0,0),(255,255,255),(59,103,162)]
def fallback(pal,idx):
 mapping=[min(range(4),key=lambda j:sum((pal[3*i+k]-fallback_palette[j][k])**2 for k in range(3))) for i in range(len(pal)//3)]
 mapping[0]=0
 out=bytearray()
 for plane in range(2):
  for y in range(96):
   row=bytearray(16)
   for x in range(120):
    if mapping[idx[y*120+x]]&(1<<plane):row[x//8]|=128>>(x%8)
   out.extend(row)
 return struct.pack('>5hIBBI',0,0,120,96,2,1,3,0,0)+out

tt=tooltypes(original);w,h,pal1,idx1=unpack(tt,1);_,_,pal2,idx2=unpack(tt,2)
assert (w,h)==(120,96)
normal=[s for s in tt if s.startswith(b'IM1=')]
report={}
for mode in ['AGA','RTG']:
 mask=(R/f'../virtualkarting/build/icon-{mode}.mask').read_bytes();assert len(mask)==175
 pal=pal2+bytes([255,255,255]);pixels=bytearray(idx2)
 for y in range(7):
  for x in range(25):
   if mask[y*25+x]:pixels[(y+1)*120+x+48]=len(pal2)//3
 assert all(a==b for i,(a,b) in enumerate(zip(idx2,pixels)) if not (1<=i//120<8 and 48<=i%120<73))
 selected=ni_selected(pal,pixels)
 w2,h2,p2,i2=unpack(selected,2);assert (w2,h2,p2,i2)==(w,h,pal,bytes(pixels))
 header=bytearray(original[:78])
 struct.pack_into('>hh',header,8,0,0);struct.pack_into('>hh',header,12,120,96)
 header[48]=3
 struct.pack_into(">H",header,16,6)
 struct.pack_into(">II",header,22,1,1)
 struct.pack_into('>II',header,50,0,1)
 struct.pack_into('>II',header,58,0x80000000,0x80000000)
 struct.pack_into('>III',header,66,0,0,65536)
 entries=[b' ',b"*** DON'T EDIT THE FOLLOWING LINES!! ***"]+normal+selected
 data=bytes(header)+fallback(pal1,idx1)+fallback(pal,pixels)+struct.pack('>I',(len(entries)+1)*4)
 for s in entries:data+=struct.pack('>I',len(s)+1)+s+b'\0'
 path=R/f'build/VK2-{mode}.info';path.write_bytes(data)
 ppm=R/f'analysis/runtime-icons/selected-{mode}.ppm'
 ppm.write_bytes(b'P6\n120 96\n255\n'+b''.join(pal[i*3:i*3+3] for i in pixels))
 subprocess.run(['convert',str(ppm),str(ppm.with_suffix('.png'))],check=True)
 report[mode]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),normal_newicons_bytes_identical=True,selected_only_changed_in=[48,1,25,7],selected_roundtrip=True,workbench_type='TOOL',stack=65536,whdload_dependency=False,classic_planar_fallback=True)
(R/'analysis/runtime-icons/verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
