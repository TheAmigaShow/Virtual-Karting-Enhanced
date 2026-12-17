from pathlib import Path
import json,struct,statistics as S
R=Path(__file__).resolve().parents[1];D=R/'analysis/aga-rtg-320-bench';runs={};traces=[];frames=[]
for mode in ['aga','rtg']:
 runs[mode]=[]
 for repeat in [1,2]:
  b=(D/f'{mode}-{repeat}-benchmark-320.bin').read_bytes();assert len(b)==296 and b[:4]==b'VKB4'
  hz=struct.unpack_from('>I',b,4)[0];assert hz==709379
  vs=[struct.unpack_from('>6I',b,8+i*24) for i in range(12)]
  for i,v in enumerate(vs):assert v[:4]==(i//4,i%4//2,i%2,16)
  runs[mode].append(vs);traces.append((D/f'{mode}-{repeat}-live-trace.bin').read_bytes())
  if mode=='rtg':frames.append((D/f'{mode}-{repeat}-live-rtg.chunky').read_bytes())
  else:
   p=(D/f'{mode}-{repeat}-race-replay.planar').read_bytes()
   frames.append(bytes(sum(((p[plane*8000+i//8]>>(7-i%8))&1)<<plane for plane in range(8)) for i in range(64000)))
assert all(t==traces[0] for t in traces)
assert all(f==frames[0] for f in frames)
rows=[]
for view in [0,1]:
 for sample in [0,1]:
  r={'view':['cockpit','overhead'][view],'sampling':['1x1','2x2'][sample]}
  for mode in runs:
   group=[v for run in runs[mode] for v in run if v[1:3]==(view,sample)]
   r[mode]={key:S.mean(v[i]/v[3]/hz*1000 for v in group) for key,i in [('render_ms',4),('display_ms',5)]}
   r[mode]['combined_ms']=r[mode]['render_ms']+r[mode]['display_ms']
  rows.append(r)
report={'scope':'Preserved VK-Intro-AGA vs RTG R6 compatibility mode,320x200. Same FS-UAE/AROS68030 config with uaegfx installed for both. AGA display DMA active. Two runs in opposite order,3 tracks,16 frames per case:384 frames/build. Frozen simulation; traces and decoded final pixels identical. Excludes audio,startup,VBlank waiting and buffer-switch timing. AGA display=C2P plus planar overlays for2x2; RTG display=WriteChunkyPixels. Not physical68030 or WinUAE FPS.','rows':rows,'traces_identical':True,'decoded_final_frames_identical':True}
(R/'analysis/aga-rtg-320-benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# AGA versus RTG at 320x200','',report['scope'],'','| View | Sampling | AGA render | AGA display | AGA combined | RTG render | RTG upload | RTG combined |','|---|---|---:|---:|---:|---:|---:|---:|']
for r in rows:
 values=[r[m][k] for m in ['aga','rtg'] for k in ['render_ms','display_ms','combined_ms']]
 lines.append('| '+r['view']+' | '+r['sampling']+' | '+' | '.join(f'{v:.2f} ms' for v in values)+' |')
(R/'analysis/AGA_RTG_320_BENCHMARK.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
