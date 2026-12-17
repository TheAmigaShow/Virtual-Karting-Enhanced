"""Count actual CPU memory accesses in the current Kalms C2P harness."""
import json
import struct
from pathlib import Path
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MEM_READ
from unicorn.m68k_const import *
from cpu_hunks import load_hunks

ROOT = Path(__file__).resolve().parents[1]
u, bases = load_hunks(ROOT / 'build/c2p_harness.hunk')
init, convert = struct.unpack('>2I', u.mem_read(bases[0], 8))
source, target, size = 0x180000, 0x200000, 64000
pixels = bytes((i * 37 + i // 320) & 255 for i in range(size))
u.mem_write(source, pixels + bytes(32))

def call(pc):
    u.reg_write(UC_M68K_REG_SR, 0x2000)
    u.reg_write(UC_M68K_REG_A7, 0x3f0000)
    u.mem_write(0x3f0000, struct.pack('>I', 0x3f1000))
    u.emu_start(pc, 0x3f1000, count=1000000)
    assert u.reg_read(UC_M68K_REG_PC) == 0x3f1000

for reg, value in [(UC_M68K_REG_D0,320), (UC_M68K_REG_D1,200), (UC_M68K_REG_D3,0)]:
    u.reg_write(reg, value)
call(init)
counts = dict(chunky_read_bytes=0, chunky_padding_read_bytes=0,
              planar_read_bytes=0, planar_write_bytes=0)
writes = bytearray(size)

def access(uc, kind, address, length, value, data):
    if source <= address < source + size + 32:
        assert kind == UC_MEM_READ
        key = 'chunky_read_bytes' if address < source + size else 'chunky_padding_read_bytes'
        counts[key] += length
    if target <= address < target + size:
        key = 'planar_read_bytes' if kind == UC_MEM_READ else 'planar_write_bytes'
        counts[key] += length
        if kind != UC_MEM_READ:
            for offset in range(address-target, address-target+length):
                writes[offset] += 1

u.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, access)
u.reg_write(UC_M68K_REG_A0, source)
u.reg_write(UC_M68K_REG_A1, target)
call(convert)
assert counts['chunky_read_bytes'] == size * 2, counts
assert counts['planar_read_bytes'] == 0, counts
assert counts['planar_write_bytes'] == size, counts
assert min(writes) == max(writes) == 1
expected = bytearray(size)
for i, pixel in enumerate(pixels):
    for plane in range(8):
        expected[plane * 8000 + i // 8] |= ((pixel >> plane) & 1) << (7 - i % 8)
assert bytes(u.mem_read(target, size)) == expected
report = dict(counts, planar_writes_per_byte=1, output='exact independent bitplane packing',
              scope='C2P CPU accesses only; excludes display DMA and RTG driver internals')
(ROOT / 'analysis/c2p-memory-traffic.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report, indent=2))
