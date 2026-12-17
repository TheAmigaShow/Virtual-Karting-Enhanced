from pathlib import Path
import json,struct,statistics as S
R=Path(__file__).resolve().parents[1];D=R/'analysis/rtg-benchmark-256';runs={};trace=(D/'old-1-trace.bin').read_bytes()
for label in ['old','new']:
 runs[label]=[]
 for repeat in range(1,4):
  assert (D/f'{label}-{repeat}-trace.bin').read_bytes()==trace
  data=(D/f'{label}-{repeat}.bin').read_bytes();assert data[:4]==b'VKB4' and len(data)==296
  hz=struct.unpack_from('>I',data,4)[0];assert hz==709379
  rows=[]
  for i in range(12):
   track,view,mode,frames,render,upload=struct.unpack_from('>6I',data,8+i*24)
   assert (track,view,mode,frames)==(i//4,i%4//2,i%2,16)
   assert 0<render<frames*hz and 0<upload<frames*hz
   rows.append(dict(track=track,view=view,mode=mode,render_ms=render/frames/hz*1000,upload_ms=upload/frames/hz*1000))
  runs[label].append(rows)
summary=[]
for view in [0,1]:
 for mode in [0,1]:
  entry={'view':['cockpit','overhead'][view],'mode':['1x1','2x2'][mode]}
  for label in ['old','new']:
   entry[label]={metric:S.median([S.mean(r[metric] for r in run if r['view']==view and r['mode']==mode) for run in runs[label]]) for metric in ['render_ms','upload_ms']}
  entry['render_reduction_percent']=(1-entry['new']['render_ms']/entry['old']['render_ms'])*100
  summary.append(entry)
a=(R/'emulation/dh0/Bench256Old/live-rtg.chunky').read_bytes();b=(R/'emulation/dh0/Bench256New/live-rtg.chunky').read_bytes();assert len(a)==len(b)==320*256 and a==b
report={'dimensions':[320,256],'scope':'FS-UAE/AROS ReadEClock; generic R2 viewport vs specialised 68030 span path; identical native projection, no 200-row scaling','repeats':3,'tracks':3,'frames_per_case':16,'frames_per_build':576,'state_traces_identical':True,'final_frame_identical':True,'summary':summary,'runs':runs,'excludes':['startup','audio','VBlank wait'],'caveat':'Not real 68030 or WinUAE FPS. Bench-only premature/incorrect-pitch attempts discarded.'}
(R/'analysis/rtg-benchmark-256.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# Native 320x256 fast-span benchmark','','Same FS-UAE/AROS config; 3 tracks, 2 views, 2 modes, 3 repeats; 576 measured frames per build. Native projection and final frame identical; all simulation/camera traces identical. ReadEClock timings exclude startup, audio and VBlank waiting. Not hardware/WinUAE FPS.','','| View | Mode | R2 render ms | Fast render ms | Reduction |','|---|---|---:|---:|---:|']
for e in summary:lines.append(f"| {e['view']} | {e['mode']} | {e['old']['render_ms']:.2f} | {e['new']['render_ms']:.2f} | {e['render_reduction_percent']:.1f}% |")
(R/'analysis/RTG_BENCHMARK_256.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
