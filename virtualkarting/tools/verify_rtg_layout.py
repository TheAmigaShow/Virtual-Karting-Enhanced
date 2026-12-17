from pathlib import Path
import ctypes as C,subprocess,json
R=Path(__file__).resolve().parents[1]
subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-shared','-fPIC','prototype/rtg_layout.c','-o','build/rtg_layout_host.so'],cwd=R,check=True)
lib=C.CDLL(str(R/'build/rtg_layout_host.so'))
class Layout(C.Structure):
 _fields_=[(n,C.c_uint32) for n in ['width','height','pitch','bytes','art_x','art_y','art_w','art_h']]+[(n,C.c_int32) for n in ['scene_x0','scene_dx','scene_dy']]
lib.rtg_layout_make.argtypes=[C.POINTER(Layout),C.c_uint32,C.c_uint32]
lib.rtg_layout_maps.argtypes=[C.POINTER(Layout)]+[C.POINTER(C.c_uint32)]*4
lib.rtg_art_prepare.argtypes=[C.POINTER(Layout),C.POINTER(C.c_ubyte),C.POINTER(C.c_ubyte),C.POINTER(C.c_uint32),C.POINTER(C.c_uint32),C.c_ubyte]
lib.rtg_horizon_y.argtypes=[C.POINTER(Layout),C.c_int32]
reports=[]
source=bytes((x//8+y//8)%251 for y in range(200) for x in range(320));src=(C.c_ubyte*64000).from_buffer_copy(source)
for w,h in [(320,240),(640,480),(800,600),(854,480),(1280,720),(1920,1080),(640,800)]:
 p=Layout();assert lib.rtg_layout_make(C.byref(p),w,h)
 x=(C.c_uint32*p.art_w)();y=(C.c_uint32*p.art_h)();xb=(C.c_uint32*321)();yb=(C.c_uint32*201)()
 lib.rtg_layout_maps(C.byref(p),x,y,xb,yb)
 buf=(C.c_ubyte*(p.bytes+64))(*([0xa5]*(p.bytes+64)))
 lib.rtg_art_prepare(C.byref(p),buf,src,x,y,253)
 assert bytes(buf[p.bytes:])==bytes([0xa5])*64
 for row in range(h):
  for col in range(p.pitch):
   inside=p.art_x<=col<p.art_x+p.art_w and p.art_y<=row<p.art_y+p.art_h
   want=source[((row-p.art_y)*200//p.art_h)*320+(col-p.art_x)*320//p.art_w] if inside else 253
   assert buf[row*p.pitch+col]==want
 assert abs(p.art_w*3-p.art_h*4)<=3
 assert xb[0]==yb[0]==0 and xb[320]==p.art_w and yb[200]==p.art_h
 assert lib.rtg_horizon_y(C.byref(p),100)==h//2
 reports.append(dict(width=w,height=h,art=[p.art_x,p.art_y,p.art_w,p.art_h],pitch=p.pitch,guard=True,nearest_neighbour_exact=True))
for w,h in [(0,0),(319,240),(320,201),(1921,1080),(640,1201),(0xffffffff,0xffffffff)]:assert not lib.rtg_layout_make(C.byref(Layout()),w,h)
a=Layout();b=Layout();lib.rtg_layout_make(C.byref(a),640,480);lib.rtg_layout_make(C.byref(b),854,480)
assert a.scene_dx==b.scene_dx and a.scene_dy==b.scene_dy and b.scene_x0<a.scene_x0
(R/'analysis/rtg-layout-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('7 resolutions: exact NN, black borders, bounds, wide-view geometry PASS')
