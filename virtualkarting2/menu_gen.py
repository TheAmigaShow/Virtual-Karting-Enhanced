"""Assemble indexed VK2 screens with their original per-screen colour tables."""
from art import *
from title_badge import stamp_title
import struct
V=Path('../virtualkarting')
data=['        section menu_assets,data','menu_images: dc.l '+','.join('screen'+str(i) for i in range(7)),
      'palettes: dc.l '+','.join('palette'+str(i) for i in range(8))]
white=[];black=[]
for i,im in enumerate(arts):
 if i==1:stamp_title(im)
 pal=bytes(im.getpalette())
 brightness=lambda n:sum(pal[3*n:3*n+3])
 white.append(max(range(256),key=brightness));black.append(min(range(256),key=brightness))
 if i==3:
  # Retain the Options heading, cover unsupported CD controls.
  im.paste(black[-1],(0,0,198,40));im.paste(black[-1],(0,40,320,200))
 (B/f'menu{i}.bin').write_bytes(im.tobytes())
 (B/f'menu{i}.rgb').write_bytes(pal)
 copper=bytearray()
 for bank in range(8):
  for low in (False,True):
   copper+=struct.pack('>HH',0x106,(bank<<13)|(0x200 if low else 0))
   for n in range(32):
    r,g,b=pal[(bank*32+n)*3:(bank*32+n+1)*3]
    v=((r&15)<<8)|((g&15)<<4)|(b&15) if low else ((r>>4)<<8)|((g>>4)<<4)|(b>>4)
    copper+=struct.pack('>HH',0x180+n*2,v)
 (B/f'menu{i}.aga').write_bytes(copper)
 (B/f'menu{i}.rtg').write_bytes(struct.pack('>I',256<<16)+b''.join(bytes([c])*4 for c in pal)+bytes(4))
 data.extend([f"screen{i}: incbin 'build/menu{i}.bin'",f'palette{i}:','        ifd LIVE_RACE',f"        incbin 'build/menu{i}.aga'",'        else',f"        incbin 'build/menu{i}.rtg'",'        endif'])
pal=(V/'build/integration-palette.rgb').read_bytes()
white.append(max(range(256),key=brightness));black.append(min(range(256),key=brightness))
data.extend(['palette7:',"        ifd LIVE_RACE","        incbin '../virtualkarting/build/integration-palette.copper'",'        else',"        incbin '../virtualkarting/build/rtg-palette32.bin'",'        endif','session_white: dc.b '+','.join(map(str,white)),'session_black: dc.b '+','.join(map(str,black)),'        section code,code'])
Path('native/menu_data.s').write_text('\n'.join(data)+'\n')
s=(V/'prototype/session_results.s').read_text()
s=s[s.index('session_time:'):s.index('result_finished:')]
s=s[:s.index('        move.b race_track_lut+255')]+s[s.index('        move.l session_palette_id,d0'):]
Path('native/text.s').write_text(s+"        include 'session_font.i'\n        even\n")
