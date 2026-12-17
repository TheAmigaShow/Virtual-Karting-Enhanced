from PIL import Image
from pathlib import Path
out=Image.new('RGB',(960,600))
for i,k in enumerate(['main','tracks','kart','options','qual','qualified','race','timeout','finished']):
 p=next(Path('build').glob(f'AGA-{k}-*.pic'))
 assert p.read_bytes()==p.with_name(p.name.replace('AGA','RTG')).read_bytes()
 pal=int(p.stem[-1])
 im=Image.frombytes('P',(320,200),p.read_bytes())
 im.putpalette((Path(f'build/menu{pal}.rgb') if pal<7 else Path('../virtualkarting/build/integration-palette.rgb')).read_bytes())
 out.paste(im,(i%3*320,i//3*200))
out.save('build/menu-sheet.png')
