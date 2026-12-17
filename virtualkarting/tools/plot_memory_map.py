from pathlib import Path
import json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
r=Path(__file__).resolve().parents[1]/'analysis';d=json.loads((r/'memory-map-groups.json').read_text())
keys=['session_assets','live_state','flyover_workspace','low_texture_state','mip_assets','everything_else']
labels=['Menus and palettes','Active original game state + assets','Flyover restore copy','Translated ground texture','Current track: mip textures','Code, buffers, diagnostics, other']
colors=['#337ca0','#519872','#d58b35','#8b78b1','#bd667d','#788797']
fig,ax=plt.subplots(figsize=(13,5.5));fig.subplots_adjust(top=.78,bottom=.42,left=.07,right=.95)
for y,b in [(1,'AGA'),(0,'RTG')]:
 left=0
 for k,c in zip(keys,colors):
  v=d[b][k]/1048576;ax.barh(y,v,left=left,height=.55,color=c);ax.text(left+v/2,y,f'{v:.2f}',ha='center',va='center',color='white',fontsize=11);left+=v
 ax.text(left+.08,y,f'{left:.2f} MiB',va='center',fontsize=11)
ax.set_yticks([1,0],['AGA','RTG']);ax.set_xlim(0,8.5);ax.set_xticks(range(9));ax.spines[['top','right','left']].set_visible(False);ax.tick_params(axis='y',length=0);ax.set_ylim(-.6,1.6)
fig.suptitle('Virtual Karting Enhanced — resident memory map',fontsize=18,x=.07,ha='left',y=.97)
fig.text(.07,.88,'Conceptual allocations in MiB, including zero-filled workspaces. Not fixed physical addresses.',fontsize=11)
fig.legend([Patch(color=c) for c in colors],labels,loc='lower left',bbox_to_anchor=(.06,.19),ncol=2,frameon=False,fontsize=11)
fig.text(.07,.115,'Additional allocations: audio samples/music ≈80 KiB Chip RAM; RTG surface + prepared artwork:',fontsize=11)
fig.text(.07,.075,'320×200: 62.5 KiB   •   320×256: 155.4 KiB   •   1920×1080: 3.76 MiB system RAM',fontsize=11)
fig.text(.07,.028,'Separate VRAM: two 1080p indexed buffers alone ≈3.96 MiB. OS, stack, driver overhead and allocation headers excluded.',fontsize=10,color='#555555')
fig.savefig(r/'current-memory-map.png',dpi=150)
