"""Differentially verify perspective setup, plus an independent half-row oracle."""
from pathlib import Path
import struct, json, random
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
R = Path(__file__).resolve().parents[1]
u, bases = load_hunks(R/'build/row1x1.hunk')
entry = struct.unpack('>I', u.mem_read(bases[0],4))[0]
BASE, TABLE, CAMERA, STACK, STOP = 0x50000, 0x100000, 0x180000, 0x190000, 0x1a0000
raw = bytearray((R/'analysis/unpacked.hunk00.bin').read_bytes())
meta = json.loads((R/'analysis/unpacked.json').read_text())[0]
for group in meta['relocations']:
    for off in group['offsets']:
        target = BASE if group['target']==0 else TABLE if group['target']==15 else 0
        struct.pack_into('>I',raw,off,(struct.unpack_from('>I',raw,off)[0]+target)&0xffffffff)
u.mem_write(BASE,bytes(raw))
tables = (R/'analysis/unpacked.hunk15.bin').read_bytes()[:0x4000]
assert any(tables), 'Original tables are not initialized'
u.mem_write(TABLE,tables)
def put(addr,v):u.mem_write(addr,struct.pack('>I',v&0xffffffff))
def signed(v):return (v+0x80000000)%0x100000000-0x80000000
def trunc(n,d):return (abs(n)//abs(d)) * (-1 if (n<0)!=(d<0) else 1)
def result():return tuple(u.reg_read(reg) for reg in [UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D6,UC_M68K_REG_D7])
def run_new(cam,row2):
    u.mem_write(CAMERA,struct.pack('>5I',*(x&0xffffffff for x in cam)))
    for reg,v in [(UC_M68K_REG_SR,0x2000),(UC_M68K_REG_A0,CAMERA),(UC_M68K_REG_A1,TABLE),(UC_M68K_REG_D0,row2),(UC_M68K_REG_A7,STACK)]:u.reg_write(reg,v&0xffffffff)
    put(STACK,STOP);u.emu_start(entry,STOP,count=1000)
    assert u.reg_read(UC_M68K_REG_PC)==STOP, hex(u.reg_read(UC_M68K_REG_PC))
    return result()
def oracle(cam,row2):
    h,x,y,n,angle=cam;den=row2-h*2;q=trunc(n*2,den if den else 2)
    t=[struct.unpack_from('>i',tables,k*0x1000+angle*4)[0] for k in range(4)]
    dy=signed(t[0]*q)>>11;dx=signed(t[1]*q)>>4
    sx=-(signed(t[2]*q-x-0x10000000)>>4)
    sy=signed(t[3]*q-y+0x20100000)>>11
    return tuple(v&0xffffffff for v in [sx,sy,dy,dx])
rng=random.Random(1059);changed=0
for case in range(300):
    cam=[rng.randrange(20,100),rng.randrange(-2**30,2**30),rng.randrange(-2**30,2**30),rng.choice([1,-1])*rng.randrange(1000,2**30),rng.randrange(1024)]
    row=cam[0]+rng.choice([-1,1])*rng.randrange(2,100)
    for off,v in zip([0x8494,0x8498,0x849c,0x84a0,0x84a4],cam):put(BASE+off,v)
    put(BASE+0xc960,row)
    u.emu_start(BASE+0xc842,BASE+0xc8d4,count=1000)
    original=result();actual=run_new(cam,row*2)
    assert actual==original,(case,actual,original)
    assert actual==oracle(cam,row*2)
    half=run_new(cam,row*2+1)
    assert half==oracle(cam,row*2+1),(case,'half-row')
    changed+=half!=actual
assert changed>0
print(f'PASS: 300 original rows match game instructions; 300 half-rows match independent arithmetic; {changed} differ from adjacent rows.')

# Exact horizon handling and numerators whose doubled value needs 64 bits.
for n in [-2147483647, -1500000000, -1, 0, 1, 1500000000, 2147483647]:
    cam = [50, 0, 0, n, 173]
    for delta in [0, -4, -3, 3, 4]:
        assert run_new(cam, 100+delta) == oracle(cam, 100+delta)
print('PASS: horizon fallback, signed rounding, and 64-bit doubled numerators.')
