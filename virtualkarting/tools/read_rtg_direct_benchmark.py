from pathlib import Path
import struct,json,statistics as S
R=Path(__file__).resolve().parents[1];D=R/'analysis/rtg-direct-bench';rows=[]
for h in [200,256]:
 runs={}
 for label in ['milestone','direct']:
  runs[label]=[]
  for n in [1,2]:
   b=(D/f'{label}-{h}-{n}-direct-benchmark.bin').read_bytes();assert b[:4]==b'VKD1' and len(b)==392
   hz=struct.unpack_from('>I',b,4)[0];assert hz==709379
   vs=[struct.unpack_from('>8I',b,8+i*32) for i in range(12)]
   for i,v in enumerate(vs):
    assert v[:4]==(i//4,i%4//2,i%2,16)
    assert sum(v[4:7])==v[7]
   runs[label].extend(vs)
 for n in [1,2]:
  for suffix in ['live-trace.bin','live-rtg.chunky']:
   assert (D/f'milestone-{h}-{n}-{suffix}').read_bytes()==(D/f'direct-{h}-{n}-{suffix}').read_bytes(),(h,n,suffix)
 for view in [0,1]:
  for sample in [0,1]:
   r={'height':h,'view':['cockpit','overhead'][view],'sampling':['1x1','2x2'][sample]}
   for label,vs in runs.items():
    group=[v for v in vs if v[1:3]==(view,sample)]
    r[label]={k:S.mean(v[i]/16/hz*1000 for v in group) for k,i in [('render_ms',4),('present_ms',5),('pace_ms',6),('total_ms',7)]}
   r['paced_reduction_percent']=(1-r['direct']['total_ms']/r['milestone']['total_ms'])*100;rows.append(r)
report={'scope':'R6 milestone vs direct bitmap prototype; same AROS20261211 ROM/driver, FS-UAE68030. Two reversed-order runs,3 tracks,16 frames/case,384frames/build/resolution. Native CGX path; P96 validated only with API mocks. Rendering includes lock/unlock in direct mode. Presentation includes flip, safe/display-message wait and palette refresh. Milestone extra WaitTOF reported separately; direct skips redundant WaitTOF. Startup/audio/simulation excluded. Results are not hardware/WinUAE FPS.','decoded_frames_identical':True,'traces_identical':True,'rows':rows}
(R/'analysis/rtg-direct-benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# Direct bitmap versus R6 milestone','',report['scope'],'','| Mode | View | Samples | R6 render/present/pace ms | Direct render/present/pace ms | R6 total ms | Direct total ms |','|---|---|---|---:|---:|---:|---:|']
for r in rows:
 values=[' / '.join(f"{r[label][k]:.2f}" for k in ['render_ms','present_ms','pace_ms']) for label in ['milestone','direct']]
 lines.append(f"|320x{r['height']}|{r['view']}|{r['sampling']}|{values[0]}|{values[1]}|{r['milestone']['total_ms']:.2f}|{r['direct']['total_ms']:.2f}|")
(R/'analysis/RTG_DIRECT_BENCHMARK.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
