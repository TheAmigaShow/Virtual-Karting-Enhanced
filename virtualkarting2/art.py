from pathlib import Path
from PIL import Image
import numpy as np
def decode(b):
 pal=b''.join(b[64000+j*4+1:64000+j*4+4] for j in range(256))
 pix=np.unpackbits(np.frombuffer(b[:64000],np.uint8).reshape(8,-1),axis=1)
 im=Image.frombytes('P',(320,200),np.packbits(pix.T,axis=1,bitorder='little').tobytes());im.putpalette(pal)
 return im
B=Path('build')
arts=[decode(Path('h13').read_bytes()[i*65024:]) for i in range(3)]+[decode((B/name).read_bytes()) for name in ('SOP1','SKP1','STP1','STP2')]
if __name__=='__main__':
 im=Image.new('RGB',(960,600))
 for j,pic in enumerate(arts):im.paste(pic,(j%3*320,j//3*200))
 im.save('build/art.png')
