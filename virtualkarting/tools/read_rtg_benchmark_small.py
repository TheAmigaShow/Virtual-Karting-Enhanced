"""Compare current R4 render and upload costs; geometry differs across heights."""
from pathlib import Path
import struct,json,statistics as S
R=Path(__file__).resolve().parents[1];D=R/'analysis/rtg-benchmark-small'
runs={};traces=[]
for height in [200,240,256]:
 runs[height]=[]
 for repeat in [1,2]:
  data=(D/f'{height}-{repeat}.bin').read_bytes()
  assert data[:4]==b'VKB4' and len(data)==296
  hz=struct.unpack_from('>I',data,4)[0];assert hz==709379
  rows=[]
  for i in range(12):
   track,view,mode,frames,render,upload=struct.unpack_from('>6I',data,8+i*24)
   assert (track,view,mode,frames)==(i//4,i%4//2,i%2,16)
   assert 0<render<frames*hz and 0<upload<frames*hz
   rows.append(dict(track=track,view=view,mode=mode,render_ms=render/frames/hz*1000,upload_ms=upload/frames/hz*1000))
  runs[height].append(rows)
  traces.append((D/f'{height}-{repeat}-trace.bin').read_bytes())
 assert len((R/f'emulation/dh0/BenchSmall{height}/live-rtg.chunky').read_bytes())==320*height
summary=[]
for view in [0,1]:
 for mode in [0,1]:
  row={'view':['cockpit','overhead'][view],'mode':['1x1','2x2'][mode]}
  for height in [200,240,256]:
   row[height]={metric:S.mean(r[metric] for run in runs[height] for r in run if r['view']==view and r['mode']==mode) for metric in ['render_ms','upload_ms']}
  summary.append(row)
report={'scope':'R4 current renderers; same frozen simulation across heights; different native projection/artwork size. FS-UAE/AROS, not WinUAE or physical 68030 FPS.','frames_per_mode':384,'state_traces_identical':all(t==traces[0] for t in traces),'excludes':['startup','audio','VBlank waits'],'summary':summary,'runs':runs}
assert report['state_traces_identical']
(D.parent/'rtg-benchmark-small.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# R4 small-mode comparison','','Two runs per resolution, three tracks, both views and render modes, 16 measured frames per case. EClock timing. Same simulation traces; images differ with native resolution/projection. Excludes startup, audio and VBlank waits. Emulator timing, not WinUAE FPS.','','| View | Mode | 200 render/upload ms | 240 render/upload ms | 256 render/upload ms |','|---|---|---:|---:|---:|']
for r in summary:
 cells=[f"{r[h]['render_ms']:.2f} / {r[h]['upload_ms']:.2f}" for h in [200,240,256]]
 lines.append('| '+r['view']+' | '+r['mode']+' | '+' | '.join(cells)+' |')
(D.parent/'RTG_BENCHMARK_SMALL.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
