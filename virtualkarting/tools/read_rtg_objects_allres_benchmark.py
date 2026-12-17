"""Verify paired captures and report group/render/frame timings separately."""
from pathlib import Path
import struct,json,statistics as S
R=Path(__file__).resolve().parents[1];D=R/'analysis/rtg-object-allres-bench';rows=[];checks=[]
for w,h in [(320,256),(1280,720),(1920,1080)]:
 runs={v:[] for v in ['old','new']}
 for repeat in [1,2]:
  frames={};traces={}
  for v in runs:
   p=D/f'{v}-{w}-{h}-{repeat}'
   b=Path(str(p)+'-mipmap-benchmark.bin').read_bytes();assert b[:4]==b'VKD1' and len(b)==392
   hz=struct.unpack_from('>I',b,4)[0];assert hz==709379
   objs=struct.unpack('>12I',Path(str(p)+'-object-group.bin').read_bytes())
   cs=[struct.unpack_from('>8I',b,8+32*i) for i in range(12)]
   for i,c in enumerate(cs):assert c[:4]==(i//4,i%4//2,i%2,16) and sum(c[4:7])==c[7]
   runs[v]+=[c+(obj,) for c,obj in zip(cs,objs)]
   frames[v]=Path(str(p)+'-mipmap-frames.bin').read_bytes();traces[v]=Path(str(p)+'-live-trace.bin').read_bytes()
   assert struct.unpack('>3I',Path(str(p)+'-direct-status.bin').read_bytes())[:2]==(1,1)
  assert frames['old']==frames['new'],(w,h,repeat,'image mismatch')
  assert traces['old']==traces['new'],(w,h,repeat,'simulation mismatch')
  checks.append({'width':w,'height':h,'repeat':repeat,'all12_images_identical':True,'trace_identical':True,'direct_cgx':True})
 for view in [0,1]:
  for step in [0,1]:
   row={'width':w,'height':h,'view':['cockpit','overhead'][view],'sampling':['1x1','2x2'][step]}
   for v,cs in runs.items():
    group=[c for c in cs if c[1:3]==(view,step)]
    row[v]={k:S.mean(c[i]/16/hz*1000 for c in group) for k,i in [('object_ms',8),('render_ms',4),('present_ms',5),('pace_ms',6),('frame_ms',7)]}
   row['object_reduction_pct']=(1-row['new']['object_ms']/row['old']['object_ms'])*100
   row['render_reduction_pct']=(1-row['new']['render_ms']/row['old']['render_ms'])*100
   rows.append(row)
config=json.loads((R/'analysis/rtg-object-allres-bench-config.json').read_text())
report={'scope':config['scope'],'all_images_identical':True,'all_traces_identical':True,'rows':rows,'checks':checks}
(R/'analysis/rtg-object-allres-benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# RTG object path: before/after','',report['scope'],'','|Mode|Sampling|Objects before|Objects after|Change|Render before|Render after|Frame before|Frame after|','|---|---|---:|---:|---:|---:|---:|---:|---:|']
for x in rows:
 if x['view']=='cockpit':lines.append(f"|{x['width']}x{x['height']}|{x['sampling']}|{x['old']['object_ms']:.2f}ms|{x['new']['object_ms']:.2f}ms|{x['object_reduction_pct']:.1f}% lower|{x['old']['render_ms']:.2f}ms|{x['new']['render_ms']:.2f}ms|{x['old']['frame_ms']:.2f}ms|{x['new']['frame_ms']:.2f}ms|")
lines+=['','All captured scenes match the accepted milestone exactly; simulation traces match. This measures one frozen camera per track and both views, not a full-race performance distribution. Lower-resolution differences may be emulator noise because those modes already had the faster object path. Object time is a subset of render time. Present and pacing waits are included only in frame totals.','']
(R/'analysis/RTG_OBJECT_ALLRES_BENCHMARK.md').write_text('\n'.join(lines));print('\n'.join(lines))
