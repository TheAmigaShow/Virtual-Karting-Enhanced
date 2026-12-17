"""Package OTM/title/credits/quit with exact rebuilds; preserve baseline."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,zipfile

R=Path(__file__).resolve().parents[1]
sha=lambda data:hashlib.sha256(data).hexdigest()
old=R/'build/VK-Presentation-AGA-RTG.zip'
oldsha='2085b35bd25fa5c33df3afbcc4f71c44de32456c9b563fff183aebb6dae86eab'
assert sha(old.read_bytes())==oldsha
with zipfile.ZipFile(old) as z:
    payload={n:(R/n[7:]).read_bytes() if (R/n[7:]).is_file() else z.read(n)
             for n in z.namelist() if n.startswith('Source/') and n!='Source/BUILD.txt'}
extras=['prototype/session_settings.s','tools/verify_settings.py','tools/test_native_settings.py',
        'tools/package_settings.py','tools/verify_scene_builds.py','tools/verify_planar_aga.py',
        'tools/verify_compose_rtg.py','tools/verify_resolution.py','tools/cpu_hunks.py',
        'tools/run_aros_display.py','tools/emulator_input.py','tools/verify_native_menus.py',
        'tools/verify_session_records.py','tools/build_performance.py',
        'analysis/SETTINGS_INTEGRATION.md','analysis/SETTINGS_README.txt','analysis/GAME_COMPLETION.md']
extras += ['prototype/session_presentation.s','tools/prepare_presentation_assets.py','tools/verify_presentation.py','tools/verify_presentation_regressions.py','tools/test_native_presentation.py','tools/package_presentation.py','analysis/PRESENTATION_README.txt','analysis/PRESENTATION_INTEGRATION.md','artwork/enhanced-classic.png']
extras += [str(p.relative_to(R)) for p in (R/'build').glob('presentation*') if p.is_file()]
extras += ['analysis/unpacked.hunk12.bin','analysis/unpacked.hunk24.bin','analysis/unpacked.json',
           'analysis/presentation-audit/title.chunky','analysis/presentation-audit/credits.mono']
extras += ['tools/verify_intro.py','tools/verify_intro_regressions.py','tools/test_native_intro.py','tools/package_intro.py','analysis/INTRO_README.txt','analysis/INTRO_INTEGRATION.md','analysis/presentation-audit/publisher.chunky']
extras += ['prototype/workbench_launcher.s','prototype/test_workbench_launcher.s',
 'tools/prepare_runtime_icons.py','tools/test_native_runtime.py','tools/package_runtime.py',
 'tools/verify_workbench_launcher.py','analysis/runtime-launcher-verification.json',
 'emulation/aros-runtime-aga.fs-uae','emulation/aros-runtime-rtg.fs-uae',
 'analysis/RUNTIME_README.txt','artwork/runtime-icon-labels.png',
 'build/icon-AGA.mask','build/icon-RTG.mask','original/VirtualKartingAGA/VirtualKartingAGA.info',
 'original/VirtualKartingAGA.info','analysis/runtime-native-verification.json',
 'analysis/runtime-icons/verification.json']
for n in extras:payload['Source/'+n]=(R/n).read_bytes()
payload['README.txt']=(R/'analysis/INTRO_README.txt').read_bytes()
payload['DEVELOPMENT_JOURNAL.md']=(R/'DEVELOPMENT_JOURNAL.md').read_bytes()
payload['GAME_COMPLETION.md']=(R/'analysis/GAME_COMPLETION.md').read_bytes()
payload['SETTINGS_INTEGRATION.md']=(R/'analysis/SETTINGS_INTEGRATION.md').read_bytes()
for n in ['read_performance.py','read_scene_costs.py','read_memory_layout.py']:
    payload[n]=(R/'tools'/n).read_bytes()
reports=['intro-verification.json','intro-settings-verification.json','intro-storage-verification.json','intro-qualifying-verification.json','presentation-palette.json']
for mode in ['aga','rtg']:
    reports.extend([f'intro-{mode}-verification.json',f'intro-{mode}-native.json'])
for n in reports:payload['Verification/'+n]=(R/'analysis'/n).read_bytes()
payload['INTRO_INTEGRATION.md']=(R/'analysis/INTRO_INTEGRATION.md').read_bytes()
payload['PRESENTATION_INTEGRATION.md']=(R/'analysis/PRESENTATION_INTEGRATION.md').read_bytes()
for mode in ['AGA','RTG']:
    for when in [4,7,30,35]:
        payload[f'Verification/{mode}-{when:02}.png']=(R/f'analysis/intro-native/{mode}/options_quit/{when:02}.png').read_bytes()
payload['Verification/title-320x200.png']=(R/'analysis/enhanced-title-native.png').read_bytes()
commands=[]
with tempfile.TemporaryDirectory(dir='/tmp',prefix='vk-intro-package-') as temp:
    root=Path(temp)
    for n,data in payload.items():
        if n.startswith('Source/'):
            path=root/n[7:];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    for mode in ['AGA','RTG']:
        name='VK-Intro-'+mode
        binary=(R/'build'/name).read_bytes()
        payload[mode+'/'+name]=binary
        payload[mode+'/README.txt']=payload['README.txt']
        flags=['-DAGA_DIRECT_LOW=1','-DAGA_FIXED_C2P=1'] if mode=='AGA' else []
        args=['-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1',
              '-DPERF_PROFILE=1','-DSCENE_PROFILE=1','-DGROUND_FAST=1','-DMEMORY_PROFILE=1',
              '-DPERSIST_SETTINGS=1','-DNATIVE_PRESENTATION=1',*flags,'-Fhunkexe','-kick1hunks','-Iprototype',
              '-Iprototype/include','-Ivendor/kalms-c2p','-o',name,'prototype/vk_live_'+mode.lower()+'.s']
        subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),*args],cwd=root,check=True)
        assert (root/name).read_bytes()==binary
        for report,key in [('intro-'+mode.lower()+'-verification.json','binary_sha256'),
                           ('intro-'+mode.lower()+'-native.json','sha256')]:
            assert json.loads(payload['Verification/'+report])[key]==sha(binary)
        for report,key in [('intro-verification.json','sha256'),('intro-settings-verification.json','sha256'),
                           ('intro-storage-verification.json','binary_sha256'),
                           ('intro-qualifying-verification.json','binary_sha256')]:
            records=json.loads(payload['Verification/'+report])
            entry=next(x for x in records if x.get('backend',x.get('mode'))==mode)
            assert entry[key]==sha(binary)
        commands.append('vasmm68k_mot '+' '.join(args))
payload['Source/BUILD.txt']=('From Source with vasm on PATH; prepared assets included:\n'+
    '\n'.join(commands)+'\nCPU tests require Python/Unicorn and binaries in build/.\n'+
    'Image parity tests additionally require the preserved display baseline executables.\n'+
    'Native tests require the separate FS-UAE/AROS environment described in emulation/README.md.\n').encode()
payload['SHA256SUMS.txt']=''.join(sha(d)+'  '+n+'\n' for n,d in sorted(payload.items())).encode()
out=R/'build/VK-Intro-AGA-RTG.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for n,d in payload.items():z.writestr(n,d)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for line in z.read('SHA256SUMS.txt').decode().splitlines():
        digest,n=line.split('  ',1);assert sha(z.read(n))==digest
assert sha(old.read_bytes())==oldsha
report=dict(archive=out.name,bytes=out.stat().st_size,sha256=sha(out.read_bytes()),
            exact_source_rebuilds=['AGA','RTG'],zip_crc=True,entry_hashes=True,
            preserved_baseline_sha256=oldsha)
(R/'analysis/intro-package-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
