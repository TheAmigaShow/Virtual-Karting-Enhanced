from pathlib import Path
import struct,json,statistics as S
R=Path(__file__).resolve().parents[1];D=R/'analysis/rtg-r5-bench';rows=[]
for w,h in [(320,200),(320,240),(320,256),(640,480),(1280,720)]:
 data={}
 for label in ['old','new']:
  prefix=D/f'VK-R5-{label}-{w}-{h}'
  b=Path(str(prefix)+'-benchmark-320.bin').read_bytes();assert b[:4]==b'VKB4' and len(b)==296
  hz=struct.unpack_from('>I',b,4)[0];assert hz==709379
  values=[struct.unpack_from('>6I',b,8+i*24) for i in range(12)]
  for i,v in enumerate(values):assert v[:4]==(i//4,i%4//2,i%2,8)
  data[label]=values
  if w==320 and h in [240,256]:
   repeat=R/'analysis/rtg-r5-bench-repeat'/f'VK-R5-{label}-{w}-{h}-benchmark-320.bin'
   rb=repeat.read_bytes();assert rb[:8]==b[:8]
   rv=[struct.unpack_from('>6I',rb,8+i*24) for i in range(12)]
   for i,v in enumerate(rv):assert v[:4]==(i//4,i%4//2,i%2,8)
   data[label]+=rv
 assert (D/f'VK-R5-old-{w}-{h}-live-rtg.chunky').read_bytes()==(D/f'VK-R5-new-{w}-{h}-live-rtg.chunky').read_bytes()
 assert (D/f'VK-R5-old-{w}-{h}-live-trace.bin').read_bytes()==(D/f'VK-R5-new-{w}-{h}-live-trace.bin').read_bytes()
 if w==320 and h in [240,256]:
  rd=R/'analysis/rtg-r5-bench-repeat'
  for suffix in ['live-rtg.chunky','live-trace.bin']:
   assert (rd/f'VK-R5-old-{w}-{h}-{suffix}').read_bytes()==(rd/f'VK-R5-new-{w}-{h}-{suffix}').read_bytes()
 for view in [0,1]:
  for mode in [0,1]:
   row=dict(width=w,height=h,view=['cockpit','overhead'][view],mode=['1x1','2x2'][mode])
   for label in data:
    cases=[v for v in data[label] if v[1:3]==(view,mode)]
    row[label]={k:S.mean(v[idx]/v[3]/hz*1000 for v in cases) for k,idx in [('render_ms',4),('upload_ms',5)]}
   row['reduction_percent']=(1-row['new']['render_ms']/row['old']['render_ms'])*100;rows.append(row)
report=dict(scope='R4 vs R5 renderer only, before requested unscaled player change. Same frozen simulation and final full-frame bytes per resolution. Two runs each at 320x240/256, one at other sizes; 3 tracks, 8 frames/case. EClock FS-UAE/AROS; excludes startup/audio/VBlank. Not hardware or WinUAE FPS.',rows=rows)
(R/'analysis/rtg-r5-benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# R5 renderer benchmark','',report['scope'],'','| Resolution | View | Mode | Before ms | After ms | Render reduction |','|---|---|---|---:|---:|---:|']
for r in rows:lines.append(f"| {r['width']}x{r['height']} | {r['view']} | {r['mode']} | {r['old']['render_ms']:.2f} | {r['new']['render_ms']:.2f} | {r['reduction_percent']:.1f}% |")
(R/'analysis/RTG_R5_BENCHMARK.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
