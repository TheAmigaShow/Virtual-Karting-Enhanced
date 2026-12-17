"""Summarise fixed-state EClock runs, never infer WinUAE/hardware FPS."""
from pathlib import Path
import struct,json,statistics as S,hashlib
R=Path(__file__).resolve().parents[1];D=R/'analysis/rtg-benchmark-320'
raw={};summary=[];trace=(D/'old-1-trace.bin').read_bytes()
assert len(trace)==4+struct.unpack_from('>I',trace)[0]*44
for label in ['old','new']:
 raw[label]=[]
 for n in range(1,4):
  assert (D/f'{label}-{n}-trace.bin').read_bytes()==trace,(label,n,'state mismatch')
  data=(D/f'{label}-{n}.bin').read_bytes();assert len(data)==296 and data[:4]==b'VKB4'
  hz=struct.unpack_from('>I',data,4)[0];assert hz==709379
  rows=[]
  for i in range(12):
   track,view,mode,frames,render,upload=struct.unpack_from('>6I',data,8+i*24)
   assert (track,view,mode,frames)==(i//4,(i%4)//2,i%2,32)
   assert 0<render<32*hz and 0<upload<32*hz
   rows.append(dict(track=track,view=view,mode=mode,frames=frames,render_ms=render/frames/hz*1000,upload_ms=upload/frames/hz*1000))
  raw[label].append(rows)
for view in range(2):
 for mode in range(2):
  entry={'view':['cockpit','overhead'][view],'mode':['1x1','2x2'][mode]}
  for label in ['old','new']:
   measurements={}
   for metric in ['render_ms','upload_ms']:
    runs=[S.mean(row[metric] for row in run if row['view']==view and row['mode']==mode) for run in raw[label]]
    measurements[metric]={'median':S.median(runs),'min':min(runs),'max':max(runs),'runs':runs}
   entry[label]=measurements
  entry['render_ratio']=entry['new']['render_ms']['median']/entry['old']['render_ms']['median']
  summary.append(entry)
report={'scope':'Fixed-state FS-UAE/AROS EClock benchmark; not WinUAE FPS or real 68030 cycles','dimensions':[320,200],'tracks':3,'class':'125cc','repeats':3,'measured_frames_per_case_per_repeat':32,'measured_frames_per_build':1152,'warmup_frames_per_case':2,'state_trace_matches_all_runs':True,'trace_records_per_run':struct.unpack_from('>I',trace)[0],'timer':'timer.device ReadEClock, 709379 Hz','exclusions':['startup/preparation','audio playback','presentation/vblank wait'],'adaptation':'Isolated new-renderer build permits height 200; production preview minimum remains 240. Native viewport projection/scaled-overlay policy retained, so output images are not pixel-identical to legacy 320x200. No shader/loop optimisation added.','raw_runs':raw,'summary':summary,'config_sha256':hashlib.sha256((R/'emulation/aros-runtime-rtg.fs-uae').read_bytes()).hexdigest(),'binaries':{n:hashlib.sha256((R/'build'/n).read_bytes()).hexdigest() for n in ['VK-Bench320-Old','VK-Bench320-New','VK-Intro-RTG','VK-Viewport-RTG-Internal']}}
(R/'analysis/rtg-benchmark-320.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# RTG 320x200 fixed-state benchmark','', 'FS-UAE/AROS, same 68030 configuration, three tracks, two views, three repeated runs. Each case warms up twice and measures 32 frames. Camera/simulation traces match byte-for-byte across all six runs. Values are medians of the three per-run track averages.','', '| View | Sampling | Old render ms | New render ms | Ratio | Old upload ms | New upload ms |','|---|---|---:|---:|---:|---:|---:|']
for e in summary:
 vals=[e[k][metric]['median'] for k,metric in [('old','render_ms'),('new','render_ms')]]+[e['render_ratio']]+[e[k]['upload_ms']['median'] for k in ['old','new']]
 lines.append('| '+e['view']+' | '+e['mode']+' | '+' | '.join(f'{v:.2f}' for v in vals)+' |')
lines+=['','This is a substantial rendering regression. Upload is broadly unchanged. These measurements exclude startup, audio and VBlank/presentation waiting and must not be presented as game FPS or real 68030/WinUAE performance.','',report['adaptation'],'','The first exploratory wall-clock (GetSysTime) run had a backwards jump and was discarded. All reported runs use ReadEClock. Published packages and milestone executables were not changed.']
(R/'analysis/RTG_BENCHMARK_320.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
