from pathlib import Path
from PIL import Image
out=Image.new('RGB',(960,600))
for i in range(6):
 fs=sorted(Path('build').glob(f'AGA-flight{i}-*.bin'),key=lambda p:int(p.stem.split('-')[-1]))
 for j,p in enumerate(fs):
  im=Image.frombytes('P',(320,200),p.read_bytes())
  im.putpalette(Path('../virtualkarting/build/integration-palette.rgb').read_bytes())
  out.paste(im.resize((136,100)),(136*j,100*i))
out.save('build/flight-sheet.png')
