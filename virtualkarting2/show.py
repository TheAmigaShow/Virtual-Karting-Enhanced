from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
def view(s):
 im=Image.frombytes('P',(160*s,100*s),Path(f'frame{s}.raw').read_bytes())
 im.putpalette(Path('../virtualkarting/analysis/candidate-palette.rgb').read_bytes())
 return im.convert('RGB')
sheet=Image.new('RGB',(1352,562),'#101923')
draw=ImageDraw.Draw(sheet)
def label(x,y,text,size,color='white',bold=False):
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
 draw.text((x,y),text,font=font,fill=color)
label(24,16,'VIRTUAL KARTING II',25,bold=True)
label(334,21,'SCENERY STUDY    /    DISK 1    /    TRACK 1',18,'#9fb3c8')
for s,name in enumerate(['160 × 100   /   Doubled pixels','320 × 200   /   Enhanced sampling'],1):
 x=24+(s-1)*664
 label(x,61,name,20,'#ffdc77',True)
 im=view(s)
 sheet.paste(im.resize((640,400),0),(x,98))
 if s==2:im.save('VK2-320x200.png')
label(24,517,'Same camera and draw order. Both views use the original sky sampling and a provisional palette. Cockpit and rivals omitted.',17,'#bed0e1')
sheet.save('VK2-comparison.png')
