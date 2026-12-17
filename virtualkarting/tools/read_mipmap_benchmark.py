from pathlib import Path
import struct,json,statistics as S
R=Path(__file__).resolve().parents[1];D=R/'analysis/mipmap-bench';rows=[];parity=[]
for backend,height in [('AGA',200),('RTG',200),('RTG',256)]:
 runs={v:[] for v in ['milestone','off','on']}
 for repeat in [1,2]:
  pixels={};traces={}
  for variant in runs:
   p=D/f'{backend}-{height}-{variant}-{repeat}'
   b=Path(str(p)+'-mipmap-benchmark.bin').read_bytes();assert b[:4]==b'VKD1' and len(b)==392
   hz=struct.unpack_from('>I',b,4)[0];assert hz==709379
   cases=[struct.unpack_from('>8I',b,8+i*32) for i in range(12)]
   for i,c in enumerate(cases):assert c[:4]==(i//4,i%4//2,i%2,16) and sum(c[4:7])==c[7]
   runs[variant]+=cases
   pixels[variant]=Path(str(p)+'-mipmap-frames.bin').read_bytes()
   traces[variant]=Path(str(p)+'-live-trace.bin').read_bytes()
  assert pixels['milestone']==pixels['off'],(backend,height,repeat,'disabled mismatch')
  initial=R/f'analysis/mipmap-bench-initial/{backend}-{height}-on-{repeat}-mipmap-frames.bin'
  assert pixels['on']==initial.read_bytes(),(backend,height,repeat,'filtered pixels changed during dispatch optimisation')
  assert traces['milestone']==traces['off']==traces['on'],(backend,height,repeat,'trace mismatch')
  for i in range(12):
   before=pixels['off'][i*320*height:(i+1)*320*height];after=pixels['on'][i*320*height:(i+1)*320*height]
   differences=sum(a!=b for a,b in zip(before,after))
   if i%4//2:assert differences==0,(backend,height,i,'overhead changed')
   parity.append({'backend':backend,'height':height,'repeat':repeat,'track':i//4,'view':i%4//2,'sampling':i%2,'changed_pixels':differences})
 for view in [0,1]:
  for sample in [0,1]:
   r={'backend':backend,'height':height,'view':['cockpit','overhead'][view],'samples':['1x1','2x2'][sample]}
   for variant,vs in runs.items():
    group=[v for v in vs if v[1:3]==(view,sample)]
    r[variant]={k:S.mean(v[i]/v[3]/hz*1000 for v in group) for k,i in [('render_ms',4),('present_ms',5),('pace_ms',6),('total_ms',7)]}
   r['render_overhead_percent']=(r['on']['render_ms']/r['milestone']['render_ms']-1)*100
   rows.append(r)
report={'scope':'Same AROS20261211/FS-UAE68030 setup; preserved AGA and direct-CGX RTG milestone source vs mip disabled/enabled. Three tracks, both views/sampling modes;16 frames/case, two reverse-order runs;384 frames/build/resolution. Frozen simulation. AGA excludes VBlank pacing; RTG includes flip/palette waits and pacing. Rendering includes RTG lock/unlock. Not hardware or WinUAE FPS. Capture copies excluded.','disabled_all_case_pixels_identical':True,'overhead_all_case_pixels_identical':True,'simulation_traces_identical':True,'filtered_pixels_preserved_across_dispatch_revisions':True,'rows':rows,'image_checks':parity}
(R/'analysis/mipmap-benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# Cockpit ground mipmap benchmark','',report['scope'],'','| Build | Sampling | Milestone render | Mip off render | Mip on render | Change | Milestone total | Mip on total |','|---|---|---:|---:|---:|---:|---:|---:|']
for r in rows:
 if r['view']!='cockpit':continue
 lines.append(f"|{r['backend']} 320x{r['height']}|{r['samples']}|{r['milestone']['render_ms']:.2f} ms|{r['off']['render_ms']:.2f} ms|{r['on']['render_ms']:.2f} ms|{r['render_overhead_percent']:+.1f}%|{r['milestone']['total_ms']:.2f} ms|{r['on']['total_ms']:.2f} ms|")
lines+=['','All captured mip-disabled frames match the milestone. Overhead frames and simulation traces match with either setting. Filtering intentionally changes cockpit ground pixels. Totals between AGA and RTG are not comparable: only RTG totals include display synchronisation.','']
(R/'analysis/MIPMAP_BENCHMARK.md').write_text('\n'.join(lines));print('\n'.join(lines))
