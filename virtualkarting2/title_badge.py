"""Import the VK1 chrome lettering into VK2's indexed title at build time."""
from pathlib import Path
import subprocess
import numpy as np

def stamp_title(im):
    x,y,w,h=134,176,120,12
    source=Path('../virtualkarting/artwork/enhanced-classic.png')
    raw=subprocess.check_output(['convert',str(source),'-channel','A','-threshold','50%',
        '+channel','-trim','+repage','-resize',f'{w}x{h}!','-depth','8','RGBA:-'])
    rgba=np.frombuffer(raw,np.uint8).reshape(h,w,4)
    palette=np.array(im.getpalette(),np.int32).reshape(-1,3)
    rgb=rgba[:,:,:3].astype(np.int32)
    index=((rgb[:,:,None,:]-palette)**2).sum(axis=3).argmin(axis=2)
    for j,i in zip(*np.where(rgba[:,:,3]>=128)):
        im.putpixel((x+int(i),y+int(j)),int(index[j,i]))
