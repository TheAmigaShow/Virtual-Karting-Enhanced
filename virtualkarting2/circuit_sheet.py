from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
sheet=Image.new('RGB',(676,724),'#101723')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
draw=ImageDraw.Draw(sheet)
for i in range(6):
 im=Image.frombytes('P',(320,200),Path(f'build/AGA-circuit-{i}.bin').read_bytes())
 im.putpalette(Path('../virtualkarting/build/integration-palette.rgb').read_bytes())
 x,y=12+332*(i%2),10+238*(i//2)
 draw.text((x,y),f'F{i+1}',fill='#ffce58',font=font)
 draw.text((x+38,y),f'Disk {1+i//3}   /   Track{i%3}'+('    ·    Start' if i==1 else ''),fill='#dceafa',font=font)
 sheet.paste(im.convert('RGB'),(x,y+25))
sheet.save('../shared/downloads/VK2-Circuits-03.png')
