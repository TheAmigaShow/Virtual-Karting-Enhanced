from PIL import Image
from pathlib import Path
def view(buf):
 im=Image.frombytes('P',(320,200),buf)
 im.putpalette(Path('../virtualkarting/analysis/candidate-palette.rgb').read_bytes())
 return im.convert('RGB')
if __name__=='__main__':
 b=Path('pack.raw').read_bytes()
 sheet=Image.new('RGB',(640,400))
 for i in range(4):sheet.paste(view(b[i*64000:][:64000]),(320*(i%2),200*(i//2)))
 sheet.save('pack.png')
