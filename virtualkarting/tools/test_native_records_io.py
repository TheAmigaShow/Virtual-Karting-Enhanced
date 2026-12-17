"""Native AROS DOS save/reload/recovery using the same assembly as the game.

The fixture supplies controlled race results. It is not a driven lap test.
"""
import hashlib, json, os, struct, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[1]
fixture = R/'build/records-io-fixture.s'
fixture.write_text('''        section code,code
records_test_entry:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 4.w,a6
        lea dosname,a1
        moveq #0,d0
        jsr -552(a6)
        tst.l d0
        beq .return
        move.l d0,a6
        bsr live_setup
        move.l #3,session_phase
        move.l #1,session_track
        move.l #1,session_class
        move.l #5,snapshot_main+$75f0
        move.l #1200,snapshot_main+$7604
        move.l #6500,snapshot_main+$7608
        bsr session_records_collect
        clr.l session_mode
        move.l #1350,snapshot_main+$7604
        bsr session_records_collect
        move.l #1,session_mode
        bsr session_records_save
        cmp.l #1,records_status
        bne .report
        bsr session_records_init
        bsr session_records_load
        cmp.l #1200,snapshot_main+$368c
        bne .report
        cmp.l #6500,snapshot_main+$36a4
        bne .report
        cmp.l #1350,snapshot_main+$3674
        bne .report
        move.l #1,records_test_result
        move.l #1100,snapshot_main+$7604
        bsr session_records_collect
        bsr session_records_save
        cmp.l #1,records_status
        bne .report
        bsr session_records_init
        bsr session_records_load
        cmp.l #1100,snapshot_main+$368c
        bne .report
        cmp.l #2,records_generation
        bne .report
        move.l #2,records_test_result
        ; Simulate a damaged newest slot using actual DOS, then recover older.
        move.l #records_name1,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .report
        move.l d0,d7
        move.l d0,d1
        move.l #records_buffer,d2
        moveq #20,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
        bsr session_records_init
        bsr session_records_load
        cmp.l #1200,snapshot_main+$368c
        bne .report
        cmp.l #1,records_generation
        bne .report
        move.l #3,records_test_result
.report:
        move.l #records_test_name,d1
        move.l #1006,d2
        jsr -30(a6)
        tst.l d0
        beq .close
        move.l d0,d7
        move.l d0,d1
        move.l #records_test_result,d2
        moveq #4,d3
        jsr -48(a6)
        move.l d7,d1
        jsr -36(a6)
.close:
        move.l a6,a1
        move.l 4.w,a6
        jsr -414(a6)
.return:
        movem.l (sp)+,d2-d7/a2-a6
        moveq #0,d0
        rts
records_test_result: dc.l 0
records_test_name: dc.b 'PROGDIR:records-test.bin',0
        even
        include 'vk_live_aga.s'
''')
subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'), '-quiet', '-m68030',
                '-DFRESH_RACE=1', '-DSTARTUP_FLYOVER=1', '-DNATIVE_SESSION=1',
                '-Fhunkexe', '-kick1hunks', '-Iprototype', '-Iprototype/include',
                '-Ivendor/kalms-c2p', '-o', 'build/VK-Records-IO-Test', str(fixture)], cwd=R, check=True)
folder = R/'emulation/dh0/RecordsIO'
folder.mkdir(exist_ok=True)
for name in ['vk-records.0','vk-records.1','records-test.bin','display-returned.txt']:
    (folder/name).unlink(missing_ok=True)
env = dict(os.environ, LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),
           VK_XRANDR='1', VK_TEST_FOLDER='RecordsIO', VK_CAPTURE_SECONDS='4,8,12')
subprocess.run([str(R/'.venv/bin/python'), 'tools/run_aros_display.py', 'VK-Records-IO-Test'],
               cwd=R, env=env, check=True, timeout=40)
assert (folder/'display-returned.txt').exists()
assert (folder/'records-test.bin').read_bytes() == struct.pack('>I',3)
first = (folder/'vk-records.0').read_bytes()
assert len(first)==88 and first[:4]==b'VKR1'
assert struct.unpack_from('>I',first,4)[0]==1
assert struct.unpack_from('>I',first,8+9*4)[0]==1200
assert len((folder/'vk-records.1').read_bytes())==20
report = dict(environment='AROS 68030 / 2 MB Chip / 8 MB Fast', returned_to_DOS=True,
              separate_qualifying_record=True,
              save_reload=True, newest_generation_selected=True, truncated_slot_fallback=True,
              working_directory='RAM:', files_created_in='PROGDIR:',
              source_sha256=hashlib.sha256((R/'prototype/session_records.s').read_bytes()).hexdigest(),
              scope='native DOS calls with controlled results, no driven lap claim')
(R/f"analysis/{os.environ.get('VK_REPORT_PREFIX','records')}-native-io.json").write_text(json.dumps(report,indent=2)+'\n')
print(report)
