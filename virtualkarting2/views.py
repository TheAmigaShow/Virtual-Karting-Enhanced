from PIL import Image
from pathlib import Path
for name in ['game','menu','fly','low']:
 for w,h in [(854,480),(1920,1080),(640,480)]:
  im=Image.frombytes('P',(w,h),Path(f'build/{w}x{h}-{name}.bin').read_bytes())
  im.putpalette(Path('build/menu2.rgb' if name=='menu' else '../virtualkarting/build/integration-palette.rgb').read_bytes())
  im.save(f'build/{w}x{h}-{name}.png')
