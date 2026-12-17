from pathlib import Path
import struct,json,statistics as S
R=Path(__file__).resolve().parents[1];rows=[]
for h in [240,256]:
 data={'old':[],'new':[]}
 for directory in ['rtg-r6-bench','rtg-r6-bench-repeat']:
  D=R/'analysis'/directory
  if not D.exists():continue
  for label in data:
   base=D/f'VK-R6-{label}-320-{h}'
   b=Path(str(base)+'-benchmark-320.bin').read_bytes();assert b[:4]==b'VKB4' and len(b)==296
   hz=struct.unpack_from('>I',b,4)[0];assert hz==709379
   vs=[struct.unpack_from('>6I',b,8+i*24) for i in range(12)]
   for i,v in enumerate(vs):assert v[:4]==(i//4,i%4//2,i%2,16)
   data[label]+=vs
  for suffix in ['live-trace.bin','live-rtg.chunky']:
   assert (D/f'VK-R6-old-320-{h}-{suffix}').read_bytes()==(D/f'VK-R6-new-320-{h}-{suffix}').read_bytes()
 for view in [0,1]:
  for mode in [0,1]:
   r=dict(height=h,view=['cockpit','overhead'][view],mode=['1x1','2x2'][mode])
   for label,vs in data.items():
    group=[v for v in vs if v[1:3]==(view,mode)]
    r[label]={k:S.mean(v[i]/16/hz*1000 for v in group) for k,i in [('render_ms',4),('upload_ms',5)]}
   r['reduction_percent']=(1-r['new']['render_ms']/r['old']['render_ms'])*100;rows.append(r)
report=dict(scope='R5 vs R6; same unscaled artwork, exact final frames and simulation traces. Two runs in reversed build order, 3 tracks,16 frames per view/mode per run (384 frames/build/resolution). FS-UAE/AROS EClock; excludes startup/audio/VBlank waits. Not hardware/WinUAE FPS.',rows=rows)
(R/'analysis/rtg-r6-benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# R6 composition benchmark','',report['scope'],'','| Mode | View | Sampling | R5 ms | R6 ms | Reduction |','|---|---|---|---:|---:|---:|']
for r in rows:lines.append(f"| 320x{r['height']} | {r['view']} | {r['mode']} | {r['old']['render_ms']:.2f} | {r['new']['render_ms']:.2f} | {r['reduction_percent']:.1f}% |")
(R/'analysis/RTG_R6_BENCHMARK.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
