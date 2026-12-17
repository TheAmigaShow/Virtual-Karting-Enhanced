"""Check actual native WAVs for all tunes, SFX, silent results and clean exit."""
import array,json,math,struct
from pathlib import Path
R=Path(__file__).resolve().parents[1];reports=[]
for mode in ['aga','rtg']:
 proof=json.loads((R/f'analysis/music-{mode}-smoke.json').read_text())
 raw=(R/proof['wave']).read_bytes();assert raw[:4]==b'RIFF' and raw[8:12]==b'WAVE'
 p=12;chunks={}
 while p+8<=len(raw):
  tag=raw[p:p+4];n=struct.unpack_from('<I',raw,p+4)[0];chunks[tag]=raw[p+8:p+8+n];p+=8+n+(n&1)
 fmt=chunks[b'fmt '];kind,ch,rate,_,align,bits=struct.unpack_from('<HHIIHH',fmt)
 if kind==0xfffe:kind=struct.unpack_from('<I',fmt,24)[0]
 assert kind==3 and bits==32 and ch==2
 samples=array.array('f');samples.frombytes(chunks[b'data'])
 assert all(math.isfinite(x) for x in samples)
 peak=max(map(abs,samples));assert .01<peak<1,'missing audio or clipping'
 frames=len(samples)//ch;duration=frames/rate
 def rms(start,end):
  a=max(0,int(start*rate)*ch);b=min(len(samples),int(end*rate)*ch)
  block=samples[a:b];assert block
  return math.sqrt(sum(x*x for x in block)/len(block))
 events=dict(proof['events'])
 last=next(i for i in range(len(samples)-1,-1,-1) if abs(samples[i])>1e-6)/(ch*rate)
 # OpenAL begins capturing after the host process starts. Align the two
 # clocks using the abrupt quit/silence boundary, then check interior windows.
 offset=events['quit']-last
 windows={
  'menu_0':(max(2,offset+2),events['race_flyover']-1),
  'race_flyover':(events['race_flyover']+1,events['race_driving']-1),
  'race_sfx':(events['race_driving']+1,events['menu_1']-1),
  'menu_1':(events['menu_1']+1,events['qualify_flyover']-1),
  'qualifying_flyover':(events['qualify_flyover']+1,events['qualify_driving']-1),
  'qualifying_sfx':(events['qualify_driving']+1,events['results_silent']-1),
  'results':(events['results_silent']+1,events['menu_2']-1),
  'menu_2':(events['menu_2']+1,events['quit']-1)}
 levels={name:rms(a-offset,b-offset) for name,(a,b) in windows.items()}
 for name,level in levels.items():
  if name=='results':assert level<.0001,(mode,name,level)
  else:assert level>.001,(mode,name,level)
 assert duration-last>3 and rms(last+1,duration)<.0001
 if mode=='aga':assert rms(events['NTSC_display']+.3-offset,events['PAL_display']-.3-offset)>.001
 reports.append(dict(mode=mode,format='stereo 48 kHz float WAV',duration_seconds=duration,
  peak=peak,levels=levels,capture_clock_offset=offset,all_five_tunes_audible=True,
  driving_sfx_present=True,results_silent=True,exit_silent=True,no_clipping=True,
  scope='native waveform/activity validation; listening quality and WinUAE hardware timing remain user checks'))
 print(mode,'capture PASS',levels,flush=True)
(R/'analysis/music-capture-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
