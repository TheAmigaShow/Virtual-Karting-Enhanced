"""Inspect actual OpenAL wave output from the native RTG session test."""
from pathlib import Path
import struct,array,math,json
R=Path(__file__).resolve().parents[1];raw=(R/'analysis/session-rtg-audio.wav').read_bytes()
assert raw[:4]==b'RIFF' and raw[8:12]==b'WAVE';p=12;chunks={}
while p+8<=len(raw):
 tag=raw[p:p+4];n=struct.unpack_from('<I',raw,p+4)[0];chunks[tag]=raw[p+8:p+8+n];p+=8+n+(n&1)
fmt=chunks[b'fmt '];kind,channels,rate,_,align,bits=struct.unpack_from('<HHIIHH',fmt)
if kind==0xfffe:kind=struct.unpack_from('<I',fmt,24)[0]
assert kind==3 and bits==32
samples=array.array('f');samples.frombytes(chunks[b'data']);assert all(math.isfinite(x) for x in samples)
levels=[]
for sec in range(len(samples)//(rate*channels)):
 block=samples[sec*rate*channels:(sec+1)*rate*channels]
 levels.append(round(math.sqrt(sum(x*x for x in block)/len(block)),8))
assert max(levels[16:27])>.001,'No race audio captured'
idle_menu_windows=[i for i in range(3,11) if max(levels[i:i+2])<.0001]
assert idle_menu_windows,'No silent idle menu interval'
assert max(levels[-2:])<.0001,'Audio continued after return to menu/exit'
report=dict(format='32-bit float WAV',channels=channels,rate=rate,duration_seconds=len(samples)/(rate*channels),peak=max(abs(x) for x in samples),rms_per_second=levels,idle_menu_silence=True,idle_menu_windows=idle_menu_windows,race_audio_present=True,idle_exit_silence=True,scope='native sound output captured; emulated floppy drive sounds disabled; listening and hardware compatibility still need WinUAE/user validation')
(R/'analysis/session-audio-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
