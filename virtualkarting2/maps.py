from pathlib import Path
import matplotlib.pyplot as plt,numpy as np,struct
r=Path(__file__).resolve().parent
fig,axes=plt.subplots(1,6,figsize=(15,6.2),facecolor='#101922')
lut=np.fromfile(r.parent/'virtualkarting/build/race-track-lut.bin',dtype='u1')
pal=np.fromfile(r.parent/'virtualkarting/build/integration-palette.rgb',dtype='u1').reshape(-1,3)
for i,f in enumerate(sorted((r/'original').rglob('MP?'))):
 ax=axes[i];tex=np.fromfile(r/f'track{i}.decoded.bin',dtype='u1',count=524288).reshape(1024,512)
 ax.imshow(pal[lut[tex]]*.58/255,extent=(0,512,1024,0),interpolation='nearest')
 x=[];y=[];b=f.read_bytes()
 for j in range(128):
  for typ,dx,dy,angle in struct.iter_unpack('>hhhh',b[32*j:32*j+32]):
   if typ<=0:break
   x.append((j%8*64+dx/16+32)%512);y.append((j//8*64-dy/16+32)%1024)
 ax.scatter(x,y,s=4,c='#ffdb74',linewidths=0);ax.axis('off');ax.set_title(f'Disk {i//3+1}  /  Track {i%3}',color='white',fontsize=12);ax.text(.5,-.05,f'{len(x)} placements',ha='center',transform=ax.transAxes,color='#ffdb74');print(i,len(x))
fig.subplots_adjust(left=.022,right=.978,top=.84,bottom=.13,wspace=.13)
fig.text(.025,.92,'VIRTUAL KARTING II    /    Trackside object maps',color='white',fontsize=17)
fig.text(.025,.03,'Yellow dots show object origins reconstructed from the MP files. Ground colours use the first game’s palette for reference.',color='white')
fig.savefig(r/'maps.png',dpi=108)
