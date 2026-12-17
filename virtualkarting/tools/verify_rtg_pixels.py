"""Check actual C presentation conversion, row padding, bounds, and byte order."""
from pathlib import Path
import ctypes as c
R=Path(__file__).resolve().parents[1]
f=c.CDLL(str(R/'build/rtg_pixels.so')).vk_rgba_rows
f.argtypes=[c.c_void_p,c.c_size_t,c.c_size_t,c.c_void_p,c.c_size_t,c.c_size_t,c.c_size_t,c.c_size_t,c.c_void_p];f.restype=c.c_int
palette=(R/'analysis/candidate-palette.rgb').read_bytes();pal=c.create_string_buffer(palette)
for w,h,sp,dp in [(320,200,320,1280),(256,2,271,1041)]:
 src=bytes(i%256 for i in range(sp*h));s=c.create_string_buffer(src)
 dst=c.create_string_buffer(b'\xa5'*(dp*h));assert f(dst,dp*h,dp,s,len(src),sp,w,h,pal)==1
 for y in range(h):
  for x in range(w):
   i=src[y*sp+x];assert dst.raw[y*dp+x*4:y*dp+x*4+4]==palette[i*3:i*3+3]+b'\xff'
  assert dst.raw[y*dp+w*4:(y+1)*dp]==b'\xa5'*(dp-w*4)
 before=dst.raw;assert f(dst,1,dp,s,len(src),sp,w,h,pal)==0;assert dst.raw==before
 print(f'PASS: RGBA buffer conversion {w}x{h}: palette values, byte order, row padding, and bounds.')
