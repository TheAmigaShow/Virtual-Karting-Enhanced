"""Exercise assembled 1x1 samplers against a captured original preview frame.
Offline renderer study only: no objects, HUD, game loop, or RTG presentation.
"""
from pathlib import Path
import struct,json,subprocess,sys
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R=Path(__file__).resolve().parents[1]
mem=(R/'emulation/runtime/game-memory.bin').read_bytes()
base=json.loads((R/'analysis/runtime-main-base.json').read_text())['main_base']
def long(at):return struct.unpack_from('>I',mem,at)[0]
def signed(v):return (v+0x80000000)%0x100000000-0x80000000
camera=tuple(signed(long(base+0x8494+i*4)) for i in range(5))
source=long(base+0xc83e);table=long(base+0xc864);buf=long(base+0x7146)
low=signed(long(base+0xc964));horizon=camera[0]
assert low==-49 and 0<horizon<50, 'This study expects the captured preview camera'
u,b=load_hunks(R/'build/row1x1.hunk');row=struct.unpack('>I',u.mem_read(b[0],4))[0]
v,bs=load_hunks(R/'build/span1x1.hunk')
correct_wrap='--legacy' not in sys.argv
u.mem_write(0x80000,bytes(v.mem_read(bs[0],4096)))
span=struct.unpack('>I',v.mem_read(bs[0]+(4 if correct_wrap else 0),4))[0]-bs[0]+0x80000
TEX,TABLE,CAMERA,DST,STACK,STOP=0x100000,0x200000,0x280000,0x290000,0x300000,0x310000
u.mem_write(TEX,mem[source:source+0x90000]);u.mem_write(TABLE,mem[table:table+0x4000])
u.mem_write(CAMERA,struct.pack('>5I',*(x&0xffffffff for x in camera)))
frame=bytearray(320*200);compared=different=0
for out_y in range(200):
    y2=-98+out_y
    # Preserve the captured flat background beyond this perspective path.
    old_y=out_y//2
    old=mem[buf+old_y*256+48:buf+old_y*256+208]
    if y2>=2*horizon:
        line=bytes(value for value in old for _ in range(2))
    else:
        u.reg_write(UC_M68K_REG_SR,0x2000)
        for reg,val in [(UC_M68K_REG_A0,CAMERA),(UC_M68K_REG_A1,TABLE),(UC_M68K_REG_D0,y2),(UC_M68K_REG_A7,STACK)]:u.reg_write(reg,val&0xffffffff)
        u.mem_write(STACK,struct.pack('>I',STOP));u.emu_start(row,STOP,count=1000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        sx,sy,dy,dx=[u.reg_read(reg) for reg in [UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D6,UC_M68K_REG_D7]]
        u.reg_write(UC_M68K_REG_A0,DST);u.reg_write(UC_M68K_REG_A1,TEX)
        u.reg_write(UC_M68K_REG_A7,STACK);u.mem_write(STACK,struct.pack('>I',STOP))
        u.emu_start(span,STOP,count=20000);assert u.reg_read(UC_M68K_REG_PC)==STOP
        line=bytes(u.mem_read(DST,320))
        if correct_wrap:
            expected=[]
            for i in range(160):
                x=(sx-(i+1)*dx)&0xffffffff;y=(sy-(i+1)*dy)&0xffffffff
                for xx,yy in [(x,y),((x-(signed(dx)//2))&0xffffffff,(y-(signed(dy)//2))&0xffffffff)]:
                    xi=xx>>16;xi=xi-65536 if xi>=32768 else xi
                    expected.append(mem[source+(((yy&0x7fe00)+xi)&0x7ffff)])
            assert line==bytes(expected), ('full-texture wrap oracle',out_y)
        if out_y%2==0:
            compared+=160;different+=sum(a!=b for a,b in zip(line[::2],old))
    # The original visible image uses the reverse order of stored rows.
    frame[(199-out_y)*320:(200-out_y)*320]=line
pal=(R/'analysis/candidate-palette.rgb').read_bytes()
(R/'build/captured-preview-1x1.chunky').write_bytes(frame)
(R/'analysis/captured-preview-1x1.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(pal[c*3:c*3+3] for c in frame))
subprocess.run(['convert',str(R/'analysis/captured-preview-1x1.ppm'),'-filter','point','-resize','640x400',str(R/'analysis/captured-preview-1x1.png')],check=True)
result={'camera':camera,'source_address':source,'table_address':table,'buffer_address':buf,'original_samples_compared':compared,'original_sample_differences':different,'correct_signed_texture_wrap':correct_wrap,'scope':'Offline perspective scene; flat background retained; no HUD or objects'}
(R/'analysis/captured-preview-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if not correct_wrap: assert different==0, 'Legacy sampling differs from original'
else: assert different>0, 'Captured scene must exercise the corrected seam'
