"""Run actual 68030 conversion, checking output against the host-tested renderer."""
from pathlib import Path
import ctypes as C,struct,json
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
# Export entry addresses in a disposable fixture for call-count verification.
import subprocess
fixture=R/'work/rtg-benchmark-small/dispatch.s'
fixture.parent.mkdir(parents=True,exist_ok=True)
fixture.write_text((R/'prototype/rtg_scene_test.s').read_text().replace('rtg_muldiv,rtg_scene_object','rtg_muldiv,rtg_scene_object,rtg_ground_span,rtg_sky_span'))
subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-o',str(fixture.with_suffix('.hunk')),str(fixture)],cwd=R,check=True)
u,b=load_hunks(R/'work/rtg-benchmark-small/dispatch.hunk',memory_size=0x1000000)
from unicorn import UC_HOOK_CODE
make,mapping,render,muldiv=struct.unpack('>4I',u.mem_read(b[0],16))
fast_ground,fast_sky=struct.unpack('>2I',u.mem_read(b[0]+20,8))
hits={'ground':0,'sky':0}
u.hook_add(UC_HOOK_CODE,lambda *a:hits.__setitem__('ground',hits['ground']+1),begin=fast_ground,end=fast_ground)
u.hook_add(UC_HOOK_CODE,lambda *a:hits.__setitem__('sky',hits['sky']+1),begin=fast_sky,end=fast_sky)
def call(fn,args):
 u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xf00000)
 u.mem_write(0xf00000,struct.pack('>'+str(len(args)+1)+'I',0xf10000,*[v&0xffffffff for v in args]))
 u.emu_start(fn,0xf10000,count=200000000)
 assert u.reg_read(UC_M68K_REG_PC)==0xf10000
 return u.reg_read(UC_M68K_REG_D0)
for a,c,d in [(28000,2400,-1),(-123456,120,480),(123456,-120,480),(-123456,-120,-480),(2000000000,2,3)]:
 want=(abs(a*c)//abs(d))*(-1 if (a*c<0)!=(d<0) else 1)
 assert call(muldiv,[a,c,d])==want&0xffffffff
trig=(R/'build/race-trig.bin').read_bytes()[:16384];tex=(R/'build/race-texture.bin').read_bytes()
sky=bytes((x//5+y*7)&255 for y in range(71) for x in range(640));lut=bytes((x*73+19)&255 for x in range(256))
for addr,data in [(0x200000,trig),(0x210000,tex),(0x290000,sky),(0x100100,lut)]:u.mem_write(addr,data)
U=C.c_ubyte;I=C.c_int32;lib=C.CDLL(str(R/'build/rtg_scene_host.so'));reports=[]
for w,h,step,cam,mode in [(320,256,1,(0,123456,765432,7000,0),2),(320,256,2,(12,-345678,789012,14000,1023),2),(320,256,2,(-20,100,200,28000,371),1),(320,240,1,(0,123456,765432,7000,0),2),(320,240,2,(12,-345678,789012,14000,1023),2),(320,240,2,(-20,100,200,28000,371),1),(854,480,2,(12,-345678,789012,14000,1023),2)]:
 hits.update(ground=0,sky=0)
 assert call(make,[0x100000,w,h])==1
 call(mapping,[0x100000,0x110000]);u.mem_write(0x100200,struct.pack('>5i',*cam))
 p=struct.unpack('>11i',u.mem_read(0x100000,44));size=p[3]
 u.mem_write(0x400000,bytes([165])*(size+32))
 call(render,[0x100000,0x400000,0x100200,0x200000,0x210000,0x100100,0x290000,71,0x110000,mode,step])
 host=(U*(size+32))(*([165]*(size+32)));hp=(I*11)(*p);hm=(I*w)();lib.rtg_sky_map(hp,hm)
 assert list(hm)==list(struct.unpack('>'+str(w)+'i',u.mem_read(0x110000,w*4)))
 lib.rtg_scene_background(hp,host,(I*5)(*cam),(I*4096)(*struct.unpack('>4096i',trig)),(U*len(tex)).from_buffer_copy(tex),(U*256).from_buffer_copy(lut),(U*len(sky)).from_buffer_copy(sky),71,hm,mode,step)
 assert bytes(host)==bytes(u.mem_read(0x400000,size+32))
 if w==320:assert hits['ground']>0 and (mode!=2 or hits['sky']>0)
 reports.append(dict(fast_span_calls=dict(hits),width=w,height=h,step=step,m68030_output_exact=True,padding_guards=True))
(R/'analysis/rtg-small-dispatch-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
print('68030 native ground/sky, signed wide multiply/divide, pitch and guards PASS')
