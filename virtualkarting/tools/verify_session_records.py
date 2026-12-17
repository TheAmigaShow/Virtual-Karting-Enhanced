"""Execute native records code with DOS stubs; compare updates to original code."""
import hashlib, json, struct, os
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
from cpu_hunks import load_hunks

R = Path(__file__).resolve().parents[1]
reports = []
for mode in ['AGA', 'RTG']:
    binary = R / f"build/{os.environ.get('VK_BUILD_PREFIX','VK-Records')}-{mode}"
    u, bases = load_hunks(binary, memory_size=0x1000000)
    u.mem_unmap(0xbfd000, 0x3000)
    u.mem_unmap(0xdff000, 0x1000)
    code = bytes(u.mem_read(bases[0], 65536))
    def api(tag, count):
        return struct.unpack_from(f'>{count}I', code, code.index(tag) + 4)
    setup, render, keys, dst, frame, trace, due = api(b'VKAP', 7)
    reset, main, h16, heads = api(b'VKFR', 4)
    phase, track, cls, event, load_track, prepare, palette = api(b'VKSE', 7)
    active, *_ = api(b'VKFO', 7)
    init, collect, load, save, generation, slot, dirty, status = api(b'VKRC', 8)
    DOS, STOP, STACK = 0xe10000, 0xef1000, 0xef0000
    files, handles, messages = {}, {}, []
    fault = None
    def rd(a): return struct.unpack('>I', u.mem_read(a, 4))[0]
    def put(a, n): u.mem_write(a, struct.pack('>I', n & 0xffffffff))
    def records(): return bytes(u.mem_read(main + 0x3668, 72))
    def cstring(a): return bytes(u.mem_read(a, 128)).split(b'\0')[0].decode()
    def call(pc):
        u.reg_write(UC_M68K_REG_SR, 0x2000)
        u.reg_write(UC_M68K_REG_A7, STACK)
        u.reg_write(UC_M68K_REG_A6, DOS)
        put(STACK, STOP)
        u.emu_start(pc, STOP, count=10000000)
        assert u.reg_read(UC_M68K_REG_PC) == STOP
    def stub(uc, pc, size, data):
        off = pc - DOS
        d1, d2, d3 = [u.reg_read(r) for r in (UC_M68K_REG_D1, UC_M68K_REG_D2, UC_M68K_REG_D3)]
        result = 0
        if off == -30:
            name = cstring(d1)
            assert name in ['PROGDIR:vk-records.0', 'PROGDIR:vk-records.1']
            assert d2 in [1005, 1006]
            if d2 == 1006 and fault == 'open': pass
            elif d2 == 1006 or name in files:
                if d2 == 1006: files[name] = b''
                result = 100 + len(handles)
                handles[result] = name
        elif off == -42:
            payload = files[handles[d1]][:d3]
            u.mem_write(d2, payload)
            result = len(payload)
        elif off == -48:
            result = 40 if fault == 'short' else d3
            files[handles[d1]] = bytes(u.mem_read(d2, result))
        elif off == -36:
            del handles[d1]
            result = 0 if fault == 'close' else 1
        elif off == -948: messages.append(cstring(d1))
        else: raise AssertionError(off)
        u.reg_write(UC_M68K_REG_D0, result)
        sp = u.reg_read(UC_M68K_REG_A7)
        u.reg_write(UC_M68K_REG_PC, rd(sp))
        u.reg_write(UC_M68K_REG_A7, sp + 4)
    u.hook_add(UC_HOOK_CODE, stub, begin=DOS-1000, end=DOS)
    call(setup)
    assert set(struct.unpack('>18I', records())) == {0xf0000}
    call(load)
    assert rd(generation) == 0 and not files
    # The relocated original comparison code, stopping before legacy disk I/O,
    # is an independent oracle for track/class selection and finish eligibility.
    cases = 0
    for t in range(3):
        for c in range(2):
            for lap, best, total in [(0, 999999, 0), (2, 1200, 6000), (5, 1200, 6000), (5, 1600, 9000)]:
                call(init)
                initial = struct.pack('>18I', *([1500]*12 + [7500]*6))
                u.mem_write(main+0x3668, initial)
                put(track, t); put(cls, c); put(phase, 3)
                put(main+0x7618, t); u.mem_write(main+0x762a, bytes([255*c]))
                put(main+0x75f0, lap); put(main+0x7604, best); put(main+0x7608, total)
                u.emu_start(main+0x57f8, main+0x5a2c, count=10000)
                assert u.reg_read(UC_M68K_REG_PC) == main+0x5a2c
                expected = records()
                u.mem_write(main+0x3668, initial)
                call(collect)
                assert records() == expected, (mode, t, c, lap)
                cases += 1
    # Flyover/menu cannot acquire records from the embedded captured state.
    call(init); put(phase, 3); u.mem_write(active, b'\xff')
    before = records(); call(collect); assert records() == before
    u.mem_write(active, b'\0'); put(phase, 1); call(collect); assert records() == before
    # Save, recreate initialized process state, load, improve, alternate slot.
    put(phase, 3); put(track, 1); put(cls, 1)
    put(main+0x75f0, 5); put(main+0x7604, 1200); put(main+0x7608, 6500)
    call(collect); first = records(); call(save)
    assert rd(status) == 1 and rd(generation) == 1 and rd(slot) == 0
    assert len(files['PROGDIR:vk-records.0']) == 88
    call(init); call(load); assert records() == first
    put(main+0x7604, 1100); call(collect); second = records(); call(save)
    assert rd(generation) == 2 and rd(slot) == 1
    good_files = dict(files)
    call(init); call(load); assert records() == second
    # Every truncation plus header, checksum, bounds and oversized corruption
    # falls back to the previous generation without partial state application.
    newest = good_files['PROGDIR:vk-records.1']
    corruptions = [newest[:n] for n in range(88)] + [newest+b'x']
    for pos in [0, 4, 8, 31, 79, 80, 84]:
        bad = bytearray(newest); bad[pos] ^= 1; corruptions.append(bytes(bad))
    for bad in corruptions:
        files = dict(good_files); files['PROGDIR:vk-records.1'] = bad
        call(init); call(load)
        assert records() == first and rd(generation) == 1
    # DOS failures keep the previously active slot intact; dirty data remains
    # available for a retry. Read-only media remains playable with a DOS message.
    for fault in ['open', 'short', 'close']:
        files = dict(good_files); call(init); call(load)
        put(main+0x7604, 1000); call(collect)
        prior = files['PROGDIR:vk-records.1']
        call(save)
        assert rd(status) == 0xffffffff and rd(dirty) == 1
        assert files['PROGDIR:vk-records.1'] == prior
        assert rd(generation) == 2 and not handles
    fault = None
    call(save); assert rd(status) == 1 and rd(dirty) == 0
    before = dict(files); call(save); assert files == before
    reports.append(dict(mode=mode, binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                        original_comparison_cases=cases, corrupt_slot_cases=len(corruptions),
                        round_trip=True, alternate_slots=True, read_only_and_short_write=True,
                        no_hardware_mapped=True, scope='assembled code with DOS stubs'))
    print(mode, 'records PASS', flush=True)
(R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','records')}-storage-verification.json").write_text(json.dumps(reports, indent=2)+'\n')
