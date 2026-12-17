"""Render the captured scene as a ground/sky diagnostic, without objects/HUD."""
from pathlib import Path
import ctypes as C,json,struct,subprocess
R=Path(__file__).resolve().parents[1];U=C.c_ubyte;I=C.c_int32
lib=C.CDLL(str(R/'build/rtg_scene_host.so'))
m=(R/'emulation/runtime/race-memory.bin').read_bytes();b=json.loads((R/'analysis/runtime-main-base.json').read_text())['main_base']
cam=struct.unpack_from('>5i',m,b+0x8494);skyaddr=struct.unpack_from('>I',m,b+0xc2ae)[0]
sky=(U*(71*640)).from_buffer_copy(m[skyaddr:skyaddr+71*640]);tex=(U*524288).from_buffer_copy((R/'build/race-texture.bin').read_bytes());lut=(U*256).from_buffer_copy((R/'build/race-track-lut.bin').read_bytes());trig=(I*4096)(*struct.unpack('>4096i',(R/'build/race-trig.bin').read_bytes()[:16384]));pal=(R/'build/integration-palette.rgb').read_bytes()
for w in [640,854]:
 p=(I*11)();lib.rtg_layout_make(p,w,480);mapping=(I*w)();lib.rtg_sky_map(p,mapping);out=(U*p[3])()
 lib.rtg_scene_background(p,out,(I*5)(*cam),trig,tex,lut,sky,71,mapping,2,1)
 rgb=b''.join(pal[out[y*p[2]+x]*3:out[y*p[2]+x]*3+3] for y in range(480) for x in range(w))
 ppm=R/f'analysis/rtg-scene-{w}x480.ppm';ppm.write_bytes(f'P6\n{w} 480\n255\n'.encode()+rgb)
 subprocess.run(['convert',str(ppm),str(ppm.with_suffix('.png'))],check=True)
print('Scene-only diagnostics written; these are not gameplay screenshots.')
