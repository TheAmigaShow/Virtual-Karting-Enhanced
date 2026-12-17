"""Compare stronger filter with the saved gentle revision on identical scenes."""
from pathlib import Path
import struct,json,statistics as S
import numpy as np
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];D=R/'analysis/mipmap-strong-bench';rows=[];checks=[]
pal=np.frombuffer((R/'build/integration-palette.rgb').read_bytes(),np.uint8).reshape(256,3)
for backend,height in [('AGA',200),('RTG',200),('RTG',256)]:
 runs={v:[] for v in ['gentle','off','strong']}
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
  original=R/'analysis/mipmap-bench'
  assert pixels['off']==(original/f'{backend}-{height}-off-{repeat}-mipmap-frames.bin').read_bytes()
  assert pixels['gentle']==(original/f'{backend}-{height}-on-{repeat}-mipmap-frames.bin').read_bytes()
  assert traces['gentle']==traces['off']==traces['strong']
  frames={v:np.frombuffer(p,np.uint8).reshape(12,height,320) for v,p in pixels.items()}
  for i in range(12):
   a,g,c=[frames[v][i] for v in ['off','gentle','strong']]
   old=a!=g;new=a!=c;ys=np.flatnonzero(new.sum(axis=1));yg=np.flatnonzero(old.sum(axis=1))
   if i%4//2:assert not np.any(new) and not np.any(old)
   else:
    assert np.any(g!=c) and len(ys)>=len(yg)
    assert not np.any((g!=c)[:102 if height==200 else 130])
   checks.append({'backend':backend,'height':height,'repeat':repeat,'track':i//4,'view':i%4//2,'sampling':i%2,'gentle_changed_pixels':int(old.sum()),'strong_changed_pixels':int(new.sum()),'gentle_rows':yg.tolist(),'strong_rows':ys.tolist()})
  if backend=='RTG' and height==200 and repeat==1:
   im=Image.new('RGB',(960,450),'#202020');d=ImageDraw.Draw(im)
   for sample in [0,1]:
    for col,(v,label) in enumerate([('off','OFF'),('gentle','Previous filter'),('strong','Stronger filter')]):
     d.text((col*320+8,sample*225+6),label+f' - {sample+1}x{sample+1}',fill='white')
     im.paste(Image.fromarray(pal[frames[v][sample]]),(col*320,sample*225+25))
   im.save(R/'analysis/mipmap-strong-comparison.png')
 for view in [0,1]:
  for sample in [0,1]:
   row={'backend':backend,'height':height,'view':['cockpit','overhead'][view],'sampling':['1x1','2x2'][sample]}
   for v,cs in runs.items():
    group=[c for c in cs if c[1:3]==(view,sample)]
    row[v]={k:S.mean(c[i]/c[3]/hz*1000 for c in group) for k,i in [('render_ms',4),('present_ms',5),('pace_ms',6),('total_ms',7)]}
   row['render_delta_ms']=row['strong']['render_ms']-row['gentle']['render_ms'];rows.append(row)
report={'scope':'AROS/FS-UAE 68030. Previous gentle / off / stronger, frozen same simulation, three tracks, cockpit and overhead, 1x1/2x2; two reverse-order repetitions,384 frames per variant/resolution. AGA totals exclude VBlank, RTG totals include waits; not WinUAE/hardware FPS. Notice remains idle in timed cases.','off_matches_original':True,'gentle_matches_previous_capture':True,'overhead_unchanged':True,'simulation_traces_identical':True,'rows':rows,'image_checks':checks}
(R/'analysis/mipmap-strong-benchmark.json').write_text(json.dumps(report,indent=2)+'\n')
lines=['# Stronger ground filter comparison','',report['scope'],'','|Build|Sampling|Previous render|Stronger render|Change|Previous total|Stronger total|','|---|---|---:|---:|---:|---:|---:|']
for r in rows:
 if r['view']=='cockpit':lines.append(f"|{r['backend']}320x{r['height']}|{r['sampling']}|{r['gentle']['render_ms']:.2f}ms|{r['strong']['render_ms']:.2f}ms|{r['render_delta_ms']:+.2f}ms|{r['gentle']['total_ms']:.2f}ms|{r['strong']['total_ms']:.2f}ms|")
lines+=['','Off reproduces the original images; the saved gentle version reproduces its earlier captured images. Overhead and simulation traces remain identical. Stronger filtering intentionally changes a wider cockpit ground band. No additional texture memory.','']
(R/'analysis/MIPMAP_STRONG_BENCHMARK.md').write_text('\n'.join(lines));print('\n'.join(lines))
