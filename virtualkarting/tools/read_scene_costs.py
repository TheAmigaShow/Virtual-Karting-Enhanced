"""Decode scene boundaries and post-gameplay division replay (big endian v1)."""
import json,struct,sys
from pathlib import Path
SCENE_LABELS=['1x1 perspective','2x2 perspective','1x1 overhead','2x2 overhead']
def decode(path):
 data=Path(path).read_bytes();words=struct.unpack('>'+str(len(data)//4-1)+'I',data[4:]);assert words[0]==1
 if data[:4]==b'VKPS':
  assert len(data)==136
  out={}
  for i,label in enumerate(SCENE_LABELS):
   count,*v=words[1+i*8:9+i*8]
   out[label]={'frames':count}
   if count:
    out[label]['average_ms']=dict(zip(['ground_including_divisions','sky','objects','affine'],[x/count/1000 for x in v[:4]]))
    out[label]['average_counts']=dict(zip(['ground_rows_and_divides','sky_rows','submitted_objects'],[x/count for x in v[4:]]))
  return out
 if data[:4]==b'VKPD':
  assert len(data)==112
  out={}
  for i,label in enumerate(['1x1','2x2']):
   rows,h,n,reps,batches,*times=words[1+i*13:14+i*13]
   out[label]={'last_frame_ground_rows':rows,'horizon':h if h<2**31 else h-2**32,'height_numerator':n if n<2**31 else n-2**32,'repetitions_per_batch':reps,'paired_batches':batches}
   if rows and reps and batches:
    assert batches==4
    div=times[::2];ctrl=times[1::2]
    out[label].update(divide_batch_us=div,control_batch_us=ctrl,incremental_divide_ms_per_replayed_frame=(sum(div)-sum(ctrl))/reps/batches/1000,incremental_divide_us_per_row=(sum(div)-sum(ctrl))/reps/batches/rows,paired_estimates_ms_per_frame=[(a-b)/reps/1000 for a,b in zip(div,ctrl)])
  return {'scope':'Warm replay of final perspective-frame operands; paired no-DIV control; not live frame timings. Negative/noisy differences must not be treated as savings.','modes':out}
 raise ValueError('Unknown report: '+str(path))
if __name__=='__main__':
 for path in sys.argv[1:]:print(path);print(json.dumps(decode(path),indent=2))
