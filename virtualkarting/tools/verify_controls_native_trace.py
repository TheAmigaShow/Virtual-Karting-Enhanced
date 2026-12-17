"""Check retained native port-input traces and attach evidence to smoke reports."""
import hashlib,json,struct
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for mode in ['AGA','RTG']:
 folder=R/'emulation/dh0'/('Controls'+mode);name='VK-Controls-'+mode
 path=R/f'analysis/controls-{mode.lower()}-native.json'
 proof=json.loads(path.read_text())
 digest=hashlib.sha256((folder/name).read_bytes()).hexdigest()
 assert digest==proof['binary_sha256']==hashlib.sha256((R/'build'/name).read_bytes()).hexdigest()
 joy=struct.unpack('>8i',(folder/'joystick-status.bin').read_bytes())
 assert joy[0]==1 and joy[3]&0xc0000f==0xc0000f and joy[4:]==(0,0,0,0)
 trace=(folder/'live-trace.bin').read_bytes();count=struct.unpack_from('>I',trace)[0]
 assert len(trace)==4+count*44 and count>50
 rows=[trace[4+i*44:4+(i+1)*44] for i in range(count)]
 flags={row[20:24] for row in rows}
 assert {bytes([255,0,255,0]),bytes([255,0,0,255]),bytes([0,255,0,0]),bytes([0,0,255,0]),bytes(4)}<=flags
 steering=[struct.unpack_from('>i',row,24)[0] for row in rows]
 assert min(steering)<0<max(steering)
 music=struct.unpack('>8i',(folder/'music-status.bin').read_bytes())
 assert music==(1,3,3,19,2,0,6,0),music
 proof.update(music_status=music,trace_frames=count,held_states=[list(v) for v in sorted(flags)],
  steering_range=[min(steering),max(steering)],trace_sha256=hashlib.sha256(trace).hexdigest(),
  scope='FS-UAE keyboard mapped to Amiga port 2; OS-reserved standard port reads, menus/driving, keyboard mixing, audio transitions and Esc')
 path.write_text(json.dumps(proof,indent=2)+'\n')
 print(mode,'native held-state and audio checks PASS',count,'frames',flush=True)
