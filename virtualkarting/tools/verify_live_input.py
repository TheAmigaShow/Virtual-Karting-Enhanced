"""Check RAWKEY held state -> callable original tick, with register writes isolated.
The audited redirections cover this replay only, not every game mode.
"""
import collections
import hashlib
import json
import struct
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_030
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks
import trace_winuae_frame as game

u,base,R=game.u,game.base,game.R
u.mem_map(0xbf0000,0x10000);u.mem_map(0xdff000,0x1000)
u.mem_map(0x340000,0x50000)
entries=[]
for name,addr in [('driving_input',0x340000),('live_tick_bridge',0x350000)]:
    module,b=load_hunks(R/f'build/{name}.hunk',start=addr)
    u.mem_write(addr,bytes(module.mem_read(addr,0x10000)))
    entries.append(struct.unpack('>I',u.mem_read(addr,4))[0])
input_entry,tick_entry=entries
STATE,EVENT,CTX,STACK,STOP,SHADOW=0x360000,0x361000,0x362000,0x37f000,0x300000,0x380000
slot=game.bases[20]+8
poll=base+0xb8a6
u.mem_write(poll,b'\x4e\xf9'+struct.pack('>I',base+0xb8d6));u.ctl_remove_cache(poll,poll+0x30)
u.mem_write(CTX,struct.pack('>5I',base,slot,game.bases[25],STATE,SHADOW+0x1c9))

def call(entry):
    u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,STACK)
    u.mem_write(STACK,struct.pack('>I',STOP))
    regs=[UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
    saved=[u.reg_read(r) for r in regs]
    u.emu_start(entry,STOP,count=2000000)
    assert u.reg_read(UC_M68K_REG_PC)==STOP
    assert u.reg_read(UC_M68K_REG_A7)==STACK+4
    assert [u.reg_read(r) for r in regs]==saved

def events(codes):
    for i,(event_class,code) in enumerate(codes):
        p=EVENT+i*24
        u.mem_write(p,struct.pack('>IBBHH',p+24 if i+1<len(codes) else 0,event_class,0,code,0)+bytes(14))
    u.reg_write(UC_M68K_REG_A0,EVENT if codes else 0);u.reg_write(UC_M68K_REG_A1,STATE)
    call(input_entry)
    assert u.reg_read(UC_M68K_REG_D0)==(EVENT if codes else 0)
    return bytes(u.mem_read(STATE,4))

# Held keys, keyup, repeated keydown, simultaneous directions, ignored classes,
# ignored keys, and a null chain; this is the native handler's machine code.
assert events([(1,0x4c),(1,0x4f)])==bytes([255,0,255,0])
assert events([(1,0x4c),(1,0x4e)])==bytes([255,0,255,255])
assert events([(2,0xcc),(1,0x42),(1,0x45)])==bytes([255,0,255,255])
assert events([])==bytes([255,0,255,255])
assert events([(1,0xcc),(1,0xcf),(1,0xce),(1,0x4d)])==bytes([0,255,0,0])
assert events([(1,0xcd)])==bytes(4)

meta=json.loads((R/'analysis/unpacked.json').read_text())
initial=[(addr,bytes(u.mem_read(addr,meta[n]['size']))) for n,addr in game.bases.items()]
def restore():
    for addr,data in initial:u.mem_write(addr,data)
    u.ctl_remove_cache(base,base+meta[0]['size'])

audit=collections.Counter()
def hw(uc,access,addr,size,value,data):audit[(uc.reg_read(UC_M68K_REG_PC),access,addr,size)]+=1
u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,hw,begin=0xbf0000,end=0xbfffff)
u.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,hw,begin=0xdff000,end=0xdfffff)

def snapshot():
    return dict(camera=struct.unpack('>5i',u.mem_read(base+0x8494,20)),
                steering=struct.unpack('>i',u.mem_read(base+0x941c,4))[0],
                throttle=struct.unpack('>i',u.mem_read(base+0x93e4,4))[0],
                brake=struct.unpack('>i',u.mem_read(base+0x93ec,4))[0],
                hud_sha256=hashlib.sha256(bytes(u.mem_read(0x122f0,0x2e430-0x122f0))).hexdigest())
sequence=[]
for tick in range(72):
    sequence.append(bytes([255,0,255,0]) if tick<18 else bytes([255,0,0,255]) if tick<36 else bytes([0,255,0,0]) if tick<54 else bytes(4))
baseline=[]
for flags in sequence:
    u.mem_write(game.bases[25]+0x587,flags);u.mem_write(game.bases[25]+0x608,b'\0')
    for off in [0x87f2,0x8380]:
        u.mem_write(slot,struct.pack('>I',0x310000));u.mem_write(0x310000,struct.pack('>I',STOP))
        u.reg_write(UC_M68K_REG_SR,0x2000);u.reg_write(UC_M68K_REG_A7,0xdff1c9)
        u.emu_start(base+off,STOP,count=1000000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
    baseline.append(snapshot())
restore()
md=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_030)
patches=[]
for (pc,access,addr,size),count in sorted(audit.items()):
    ins=next(md.disasm(bytes(u.mem_read(pc,16)),pc))
    assert 0xdff000<=addr<0xe00000, (hex(pc),hex(addr))
    assert bytes(ins.bytes).endswith(struct.pack('>I',addr)),(ins.mnemonic,ins.op_str)
    replacement=SHADOW+addr-0xdff000
    u.mem_write(pc+ins.size-4,struct.pack('>I',replacement))
    patches.append(dict(offset=hex(pc-base),instruction=ins.mnemonic+' '+ins.op_str,address=hex(addr),access=access,size=size,count=count))
u.ctl_remove_cache(base,base+meta[0]['size'])
audit.clear()
u.mem_write(STATE,bytes(4))
previous=bytes(4)
for tick,flags in enumerate(sequence):
    changes=[(1,key+(0 if new else 0x80)) for key,old,new in zip([0x4c,0x4d,0x4f,0x4e],previous,flags) if old!=new]
    assert events(changes)==flags
    previous=flags
    old_soft=bytes(u.mem_read(slot,4))
    u.reg_write(UC_M68K_REG_A0,CTX)
    call(tick_entry)
    assert bytes(u.mem_read(slot,4))==old_soft
    assert snapshot()==baseline[tick],(tick,snapshot(),baseline[tick])
assert not audit,dict(audit)
report=dict(ticks=len(sequence),keyboard='press/release/hold/chains/repeat/ignored events exact',
            physics_camera_hud='exact match to direct original tick sequence',
            cpu_stack='restored',software_stack='restored',callee_saved_registers='preserved',
            hardware_accesses_after_redirection=0,redirected_instructions=patches,
            scope=__doc__,native_launch_status='Not integrated: relocation and full hardware-path coverage pending')
(R/'analysis/live-input-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('redirected_instructions','scope')},indent=2))
