"""Compare filter settings with the preserved cockpit filter and unfiltered flyover."""
from pathlib import Path
import json, struct, statistics as S
import numpy as np
R=Path(__file__).resolve().parents[1];D=R/'analysis/filter-extra-bench'
rows=[];checks=[];coverage=[]
variants=['previous','off','strong','extra']
for backend,height in [('AGA',200),('RTG',200),('RTG',256)]:
 runs={v:[] for v in variants}
 for repeat in [1,2]:
  frames={};traces={};cameras={}
  for v in variants:
   p=D/f'{backend}-{height}-{v}-{repeat}'
   b=Path(str(p)+'-mipmap-benchmark.bin').read_bytes()
   assert b[:4]==b'VKD1' and len(b)==968
   hz=struct.unpack_from('>I',b,4)[0];assert hz==709379
   cs=[struct.unpack_from('>8I',b,8+32*i) for i in range(30)]
   for i,c in enumerate(cs):assert c[:4]==(i//10,i%10//2,i%2,16) and sum(c[4:7])==c[7]
   runs[v]+=cs
   frames[v]=np.frombuffer(Path(str(p)+'-mipmap-frames.bin').read_bytes(),np.uint8).reshape(30,height,320)
   traces[v]=Path(str(p)+'-live-trace.bin').read_bytes()
   cameras[v]=Path(str(p)+'-filter-cameras.bin').read_bytes()
   if backend=='RTG':assert struct.unpack('>3I',Path(str(p)+'-direct-status.bin').read_bytes())[:2]==(1,1)
  assert len(set(traces.values()))==1 and len(set(cameras.values()))==1
  cam=np.frombuffer(cameras['extra'],dtype='>i4').reshape(30,7)
  for i in range(30):
   view=i%10//2
   if view==0:assert np.array_equal(frames['previous'][i],frames['strong'][i])
   elif view==1:
    for v in variants:assert np.array_equal(frames['previous'][i],frames[v][i])
   else:assert np.array_equal(frames['previous'][i],frames['off'][i])
   if view!=1:assert cam[i,5]==0 and cam[i,6]==0x5000,(i,cam[i])
   if repeat==1:
    c={'backend':backend,'height':height,'track':i//10,'view':view,'sampling':i%2+1}
    for v in ['strong','extra']:
     delta=frames[v][i]!=frames['off'][i];ys=np.flatnonzero(delta.any(axis=1))
     c[v]={'changed_pixels':int(delta.sum()),'first_row':int(ys[0]) if len(ys) else None,'last_row':int(ys[-1]) if len(ys) else None}
    coverage.append(c)
  checks.append({'backend':backend,'height':height,'repeat':repeat,'cockpit_strong_identical':True,'overhead_unchanged':True,'flyover_off_identical':True,'traces_and_cameras_identical':True,'perspective_flyovers_use_expected_track_texture':True})
 for view,indices in [('cockpit',[0]),('flyover',[2,3,4])]:
  for step in [0,1]:
   row={'backend':backend,'height':height,'view':view,'sampling':['1x1','2x2'][step]}
   for v,cs in runs.items():
    group=[c for c in cs if c[1] in indices and c[2]==step]
    row[v]={k:S.mean(c[i]/16/hz*1000 for c in group) for k,i in [('render_ms',4),('present_ms',5),('pace_ms',6),('frame_ms',7)]}
   rows.append(row)
report={'scope':'Native AROS/FS-UAE, A4000/68030 test configuration; active direct CGX for RTG. Three tracks, cockpit/overhead and three scripted flyover poses, both sampling modes, 16 frames per case, two reversed-order repeats. Relative emulator measurements, not hardware or user WinUAE FPS. AGA timings exclude VBlank; RTG frame totals include pacing. Previous AGA is the preserved stronger-filter milestone; previous RTG retains the delivered all-resolution object optimisation.','checks':checks,'coverage':coverage,'rows':rows}
(R/'analysis/filter-extra-benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# Extra filter and flyover benchmark','',report['scope'],'','All cockpit Strong captures match the previous build exactly. All overhead captures are unchanged. Flyover Off matches the previously unfiltered flyover. Simulation traces and camera/texture state match across settings.','', '|Mode|View|Sampling|Previous render|Strong render|Extra render|Previous total|Extra total|','|---|---|---|---:|---:|---:|---:|---:|']
for x in rows:
 lines.append(f"|{x['backend']} 320x{x['height']}|{x['view']}|{x['sampling']}|{x['previous']['render_ms']:.2f} ms|{x['strong']['render_ms']:.2f} ms|{x['extra']['render_ms']:.2f} ms|{x['previous']['frame_ms']:.2f} ms|{x['extra']['frame_ms']:.2f} ms|")
lines+=['','Extra uses four prefiltered levels and still one texture lookup per sample. This compares frozen scenes, not a full-race distribution. Small timing differences and paced totals are sensitive to host scheduling. The flyover comparison adds filtering where the previous build had none.','']
(R/'analysis/FILTER_EXTRA_BENCHMARK.md').write_text('\n'.join(lines));print('\n'.join(lines))
