"""Exercise original overlay selection -> native frame hook -> compositor.
Controlled state replay from WinUAE, not a claim of a running full-game port.
"""
from pathlib import Path
import struct,json,hashlib
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
import trace_winuae_frame as game
R=Path(__file__).resolve().parents[1];u=game.u;base=game.base;cop=game.bases[24];slot=game.bases[20]+8
module,mb=load_hunks(R/'build/cockpit_live.hunk',start=0x340000);adapter,hook,config=struct.unpack('>III',module.mem_read(mb[0],12))
u.mem_map(mb[0],0x4000)
u.mem_write(mb[0],bytes(module.mem_read(mb[0],0x4000)))
DST=0x320100;LUT=0x331000;STOP=0x300000;SOFT=0x310000
u.mem_map(0x320000,0x20000)
u.mem_write(base+0xf186,bytes.fromhex('4ef9')+struct.pack('>I',hook))
u.ctl_remove_cache(base+0xec92,base+0xf198)
lut=(R/'build/cockpit-palette-remap.bin').read_bytes();u.mem_write(LUT,lut)
u.mem_write(config,struct.pack('>4I',cop,DST,LUT,slot))
remap=(R/'build/track-palette-remap.bin').read_bytes();raw=(R/'analysis/winuae-replayed-frame.buffer').read_bytes();background=bytes(remap[raw[(99-y//2)*256+48+x//2]] for y in range(200) for x in range(320))
pal=(R/'build/cockpit-composited.rgb').read_bytes();guard=bytes([0xa6])*256
word=lambda a:struct.unpack('>H',u.mem_read(a,2))[0]
long=lambda a:struct.unpack('>I',u.mem_read(a,4))[0]
def put(off,v):u.mem_write(base+off,struct.pack('>I',v&0xffffffff))
def oracle():
 result=bytearray(background);descs=[]
 for pair in range(3):
  pos=word(cop+0x616+pair*8);ctl=word(cop+0x62e+pair*8)
  y=(pos>>8)|((ctl&4)<<6);end=(ctl>>8)|((ctl&2)<<7)
  if not y or end<=y:continue
  x=((pos&255)<<1)|(ctl&1);p=cop+0x67c+pair*16
  even=(word(p+2)<<16)|word(p+6);odd=(word(p+10)<<16)|word(p+14)
  descs.append(dict(pair=pair,x=x-128,y=y-65,rows=end-y,even=hex(even),odd=hex(odd)))
  a=bytes(u.mem_read(even,(end-y)*16));b=bytes(u.mem_read(odd,(end-y)*16))
  for row in range(end-y):
   for col in range(64):
    xx,yy=x-128+col,y-65+row
    if not (0<=xx<320 and 0<=yy<200):continue
    byte,bit=col//8,7-col%8
    value=sum(((plane[row*16+extra+byte]>>bit)&1)<<n for n,(plane,extra) in enumerate([(a,0),(a,8),(b,0),(b,8)]))
    if value:result[yy*320+xx]=lut[value]
 return bytes(result),descs
cases=[]
for scale in [7000,14000,28000]:
 for pose in range(5):cases.append((scale,pose,0,'visible'))
for scale in [7000,14000,28000]:
 for horizon in [-10,20,40]:cases.append((scale,2,horizon,'visible'))
for gate in ['view','cockpit','state','scale']:cases.append((14000,0,0,gate))
results=[];animation=[]
for scale,pose,horizon,gate in cases:
 u.mem_write(base+0x7620,bytes([0 if gate=='view' else 255]));u.mem_write(base+0xc7dc,bytes([0 if gate=='cockpit' else 255]));put(0x9b50,1 if gate=='state' else 0)
 put(0x84a0,100 if gate=='scale' else scale);put(0x8494,horizon)
 u.mem_write(base+0xb8a0,bytes([255 if pose>=3 else 0]));put(0x93ec,1500 if pose==3 else 2500 if pose==4 else 0);put(0x93e4,[0,150,250,0,0][pose])
 u.mem_write(DST-256,guard+background+guard);u.mem_write(slot,struct.pack('>I',SOFT));u.mem_write(SOFT,struct.pack('>I',STOP))
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xdff1c9)
 u.emu_start(base+0xec92,STOP,count=2000000)
 assert u.reg_read(UC_M68K_REG_PC)==STOP
 assert u.reg_read(UC_M68K_REG_A7)==0xdff1c9
 assert long(slot)==SOFT+4
 actual=bytes(u.mem_read(DST,64000));expected,descs=oracle();assert actual==expected,(scale,pose,horizon,gate,descs,[(i,a,b) for i,(a,b) in enumerate(zip(actual,expected)) if a!=b][:12])
 assert bytes(u.mem_read(DST-256,256))==guard and bytes(u.mem_read(DST+64000,256))==guard
 if gate=='visible':assert long(base+0xf19c)==pose
 else:assert actual==background
 results.append(dict(scale=scale,pose=pose,horizon=horizon,gate=gate,pairs=descs,sha256=hashlib.sha256(actual).hexdigest()))
 if scale==14000 and horizon==0 and gate=='visible':
  name=R/f'analysis/cockpit-pose-{pose}.ppm';name.write_bytes(b'P6\n320 200\n255\n'+b''.join(pal[v*3:v*3+3] for v in actual));animation.append(str(name))
# Feed decoded controller flags through the original input-update instructions,
# then run original overlay selection and the injected compositor hook each frame.
inputs=game.bases[25]
put(0x93e4,0);put(0x93ec,0);put(0x93e8,256);put(0x93f0,3000)
put(0x941c,0);put(0x942c,16);put(0x9424,-256);put(0x9428,256)
put(0x84a0,7000);put(0x8494,0);put(0x9b50,0)
u.mem_write(base+0x7620,b'\xff');u.mem_write(base+0xc7dc,b'\xff');u.mem_write(inputs+0x608,b'\0')
sequence=[];preview=[]
for tick in range(144):
 phase=tick//36
 flags=[1,0,1,0] if phase==0 else [1,0,0,1] if phase==1 else [0,1,0,0] if phase==2 else [0,0,0,0]
 for i,value in enumerate(flags):u.mem_write(inputs+0x587+i,bytes([value]))
 for address in [base+0xb8d6,base+0xec92]:
  u.mem_write(slot,struct.pack('>I',SOFT));u.mem_write(SOFT,struct.pack('>I',STOP));u.reg_write(UC_M68K_REG_A7,0xdff1c9)
  if address==base+0xec92:u.mem_write(DST-256,guard+background+guard)
  u.emu_start(address,STOP,count=2000000)
  assert u.reg_read(UC_M68K_REG_PC)==STOP and u.reg_read(UC_M68K_REG_A7)==0xdff1c9
 actual=bytes(u.mem_read(DST,64000));expected,descs=oracle();assert actual==expected
 assert bytes(u.mem_read(DST-256,256))==guard and bytes(u.mem_read(DST+64000,256))==guard
 steer=long(base+0x941c);steer=steer if steer<0x80000000 else steer-0x100000000
 sequence.append(dict(tick=tick,phase=phase,steering=steer,pose=long(base+0xf19c),throttle=long(base+0x93e4),brake=long(base+0x93ec),pairs=descs))
 if tick%6==0:
  path=R/f'analysis/cockpit-control-{tick:03}.ppm';path.write_bytes(b'P6\n320 200\n255\n'+b''.join(pal[v*3:v*3+3] for v in actual));preview.append(str(path))
assert sequence[35]['steering']==-256 and sequence[71]['steering']==256 and sequence[-1]['steering']==0
assert {x['pose'] for x in sequence}==set(range(5))
(R/'analysis/cockpit-control-sequence.json').write_text(json.dumps(sequence,indent=2)+'\n')
report={'cases':len(results),'controller_update_frames':len(sequence),'steering_sequence':'left/right/centre preserved through original input code','original_overlay_to_native_hook':'passed','pixel_oracle':'exact','guards':'unchanged','hardware_stack_pointer':'preserved','software_return_stack':'advanced exactly once','scope':'controlled WinUAE state replay; full native game/input integration pending','results':results}
(R/'analysis/cockpit-live-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='results'},indent=2))
import subprocess
subprocess.run(['convert','-delay','35','-loop','0',*animation,str(R/'analysis/cockpit-pose-replay.gif')],check=True)

subprocess.run(['convert','-delay','12','-loop','0',*preview,str(R/'analysis/cockpit-control-replay.gif')],check=True)
