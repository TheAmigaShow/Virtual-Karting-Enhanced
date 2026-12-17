"""Independent bitplane oracle, real artwork, guarded allocation and clipping."""
from pathlib import Path
import ctypes as C,subprocess,json
R=Path(__file__).resolve().parents[1]
subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-shared','-fPIC','prototype/rtg_layout.c','-o','build/rtg_player_host.so'],cwd=R,check=True)
lib=C.CDLL(str(R/'build/rtg_player_host.so'))
class Layout(C.Structure):
 _fields_=[('v',C.c_uint32*11)]
class Pose(C.Structure):
 _fields_=[('offset',C.c_uint32),('width',C.c_uint32),('height',C.c_uint32)]
class Atlas(C.Structure):
 _fields_=[('bytes',C.c_uint32),('poses',Pose*15)]
U=C.c_ubyte
lib.rtg_player_blit.argtypes=[C.POINTER(Layout),C.POINTER(U),C.POINTER(Atlas),C.POINTER(U),C.POINTER(U),C.c_uint32,C.c_uint32,C.c_int32,C.c_int32,C.c_uint32]
raw=(R/'build/snapshot_chip.bin').read_bytes()[0x22f60:0x22f60+0x94c0]
source=(U*len(raw)).from_buffer_copy(raw)
oracle=[]
for size in range(3):
 rows=56>>size;cols=(3-size)*64;stride=rows*16
 for pose in range(5):
  base=[0,0x6900,0x8c00][size]+pose*(3-size)*2*stride
  image=[]
  for y in range(rows):
   row=[]
   for x in range(cols):
    channel=x//64*2;bit=1<<(7-x%8);pos=base+channel*stride+y*16+x%64//8
    row.append(sum((1<<plane) for plane,offset in enumerate([0,8,stride,stride+8]) if raw[pos+offset]&bit))
   image.append(row)
  oracle.append(image)
reports=[]
for w,h in [(320,200),(320,240),(320,256),(640,480),(854,480),(1280,720),(1920,1080),(640,800)]:
 p=Layout();assert lib.rtg_layout_make(C.byref(p),w,h)
 a=Atlas();size=lib.rtg_player_layout(C.byref(p),C.byref(a));assert size==a.bytes
 buf=(U*(size+32))(*([0xa5]*(size+32)))
 lib.rtg_player_prepare(C.byref(a),buf,source)
 assert bytes(buf[size:])==b'\xa5'*32
 for i,d in enumerate(a.poses):
  orig=oracle[i];
  if w==320:assert (d.width,d.height)==(len(orig[0]),len(orig))
  expected=bytes(orig[y*len(orig)//d.height][x*len(orig[0])//d.width] for y in range(d.height) for x in range(d.width))
  assert bytes(buf[d.offset:d.offset+d.width*d.height])==expected
 # Different palette: nonzero source index may map to zero and must still draw.
 lut=(U*16)(*[0]+[(i*17)&255 for i in range(1,16)]);lut[1]=0
 pitch=p.v[2];framebytes=p.v[3]
 for kind,pose,x,y,visible in [(0,0,64,158,1),(1,4,112,-8,1),(2,2,-20,190,1),(0,1,310,180,1),(0,2,64,158,0),(3,0,64,158,1)]:
  out=(U*(framebytes+32))(*([0x77]*(framebytes+32)))
  lib.rtg_player_blit(C.byref(p),out,C.byref(a),buf,lut,kind,pose,x,y,visible)
  expected=bytearray([0x77])*framebytes
  if visible and kind<3:
   d=a.poses[kind*5+pose];left=w//2+int((x-160)*h/240);top=int(y*h/200)
   if w==320:left=x;top=y+h-200
   for yy in range(max(0,top),min(h,top+d.height)):
    for xx in range(max(0,left),min(w,left+d.width)):
     v=buf[d.offset+(yy-top)*d.width+xx-left]
     if v:expected[yy*pitch+xx]=lut[v]
  assert bytes(out[:framebytes])==expected
  assert bytes(out[framebytes:])==b'\x77'*32
 reports.append(dict(width=w,height=h,atlas_bytes=size,all_15_poses_exact=True,clipping_transparency_guards=True))
(R/'analysis/rtg-player-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('Player startup atlas: 15 real poses, eight resolutions, clipping/transparency PASS')
