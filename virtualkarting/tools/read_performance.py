"""Usage: python read_performance.py performance.bin [more files ...]"""
import struct,sys
from pathlib import Path
for name in sys.argv[1:]:
 data=Path(name).read_bytes()
 if data[:4]==b'VKPC' and len(data)==32:
  values=struct.unpack('>7I',data[4:]);assert values[0]==1
  print(name)
  for i,label in enumerate(['1x1','2x2']):
   count,conversion,overlay=values[1+i*3:4+i*3]
   if not count:print(' ',label,'no frames');continue
   print(f'  {label}: {count} frames; conversion/upload {conversion/count/1000:.3f} ms; planar overlays {overlay/count/1000:.3f} ms')
  continue
 if data[:4]==b'VKPR'  and len(data)==56:
  values=struct.unpack('>13I',data[4:]);assert values[0]==1
  print(name)
  for i,label in enumerate(['1x1','2x2']):
   count,*totals=values[1+i*6:7+i*6]
   if not count:print(' ',label,'no frames');continue
   print(' ',label,count,'frames; '+ '; '.join(f'{stage} {total/count/1000:.3f} ms' for stage,total in zip(['simulation/preparation','scene','expansion','chunky overlays','results/trace'],totals)))
  continue
 if len(data)!=48 or data[:4]!=b'VKPF':raise ValueError('Not a VK performance report: '+name)
 v=struct.unpack('>11I',data[4:]);assert v[0]==1
 print(name)
 for i,label in enumerate(['1x1','2x2']):
  count,*values=v[1+i*5:6+i*5]
  if not count:print(' ',label,'no gameplay frames');continue
  ms=[x/count/1000 for x in values]
  print(f'  {label}: {count} frames; render {ms[0]:.3f} ms; audio/palette {ms[1]:.3f} ms; conversion/upload {ms[2]:.3f} ms; presentation/wait {ms[3]:.3f} ms; measured total {sum(ms):.3f} ms')
