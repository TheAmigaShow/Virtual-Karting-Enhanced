from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sheet=Image.new('RGB',(1000,520),'#101723')
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
for j,state in enumerate((0,2)):
 for r,k in enumerate((1,2)):
  b=Path(f'build/AGA-track2-{k}-{state}.raw').read_bytes()
  assert b==Path(f'build/RTG-track2-{k}-{state}.raw').read_bytes()
  im=Image.frombytes('P',(320,200),b)
  im.putpalette(Path('../virtualkarting/build/integration-palette.rgb').read_bytes())
  x,y=12+494*j,10+254*r
  draw.text((x,y),f'{k}×{k}    /    '+['Filter off','Extra'][j],font=font,fill='#ffce58')
  sheet.paste(im.crop((40,85,280,190)).resize((480,210),Image.Resampling.NEAREST).convert('RGB'),(x,y+30))
sheet.save('../shared/downloads/VK2-Filter-04.png')
