from pathlib import Path
import numpy as np, json, hashlib
for m in ('AGA','RTG'):
 name='VK2-'+m
 proof=json.loads(Path('analysis',name+'.json').read_text())
 assert proof['returned'] and proof['sha256']==hashlib.sha256(Path('build',name).read_bytes()).hexdigest()
 a=np.fromfile('analysis/'+name+'.wav',dtype='<f4',offset=68)
 assert np.isfinite(a).all() and np.max(np.abs(a))<1
 windows=[(2,4),(9.8,11.1),(12.8,13.8),(15.8,16.8),(18.7,19.7),(21.5,22.5),(24,24.8),(25.7,26.8),(29,32)]
 levels=[float(np.sqrt(np.mean(a[int(i*96000):int(j*96000)]**2))) for i,j in windows]
 for i,level in enumerate(levels):
  if i in (6,8):assert level<.0001
  else:assert level>.001
 print(m,levels)
 Path('analysis',name+'-levels.json').write_text(json.dumps(dict(windows=windows,rms=levels,peak=float(np.abs(a).max())),indent=2))
