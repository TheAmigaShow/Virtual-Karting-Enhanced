from pathlib import Path
import json,struct,hashlib
R=Path(__file__).resolve().parents[1];D=R/'analysis/flyover-small-bench';out=[]
for backend,h in [('AGA',200),('RTG',200),('RTG',256)]:
 row={'backend':backend,'width':320,'height':h,'frames_per_variant':30}
 for suffix in ['mipmap-frames.bin','live-trace.bin','filter-cameras.bin']:
  bs=[(D/f'{backend}-{h}-{v}-1-{suffix}').read_bytes() for v in ['previous','extra']]
  assert bs[0]==bs[1],(backend,h,suffix);row[suffix]={'identical':True,'sha256':hashlib.sha256(bs[0]).hexdigest()}
 if backend=='RTG':
  for v in ['previous','extra']:assert struct.unpack('>3I',(D/f'{backend}-{h}-{v}-1-direct-status.bin').read_bytes())[:2]==(1,1)
  row['direct_CGX']=True
 out.append(row)
(R/'analysis/flyover-small-native-comparison.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
