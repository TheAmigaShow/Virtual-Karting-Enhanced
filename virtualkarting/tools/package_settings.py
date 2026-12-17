"""Package saved preferences with exact source rebuilds; preserve performance baseline."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,zipfile

R=Path(__file__).resolve().parents[1]
sha=lambda data:hashlib.sha256(data).hexdigest()
old=R/'build/VK-Sampler-AGA-RTG.zip'
oldsha='7d2513a27b40fc81627410bc1becc83f81fa7eed648a1966ffd716d4a0b37022'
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
for n in extras:payload['Source/'+n]=(R/n).read_bytes()
payload['README.txt']=(R/'analysis/SETTINGS_README.txt').read_bytes()
payload['DEVELOPMENT_JOURNAL.md']=(R/'DEVELOPMENT_JOURNAL.md').read_bytes()
payload['GAME_COMPLETION.md']=(R/'analysis/GAME_COMPLETION.md').read_bytes()
payload['SETTINGS_INTEGRATION.md']=(R/'analysis/SETTINGS_INTEGRATION.md').read_bytes()
for n in ['read_performance.py','read_scene_costs.py','read_memory_layout.py']:
    payload[n]=(R/'tools'/n).read_bytes()
reports=['settings-verification.json','settings-storage-verification.json','settings-qualifying-verification.json']
for mode in ['aga','rtg']:
    reports.extend([f'settings-{mode}-verification.json',f'settings-{mode}-native.json'])
for n in reports:payload['Verification/'+n]=(R/'analysis'/n).read_bytes()
for mode in ['AGA','RTG']:
    for stage in ['save','reload']:
        payload[f'Verification/{mode}-{stage}.png']=(R/f'analysis/settings-native/{mode}/{stage}/12.png').read_bytes()
commands=[]
with tempfile.TemporaryDirectory(dir='/tmp',prefix='vk-settings-package-') as temp:
    root=Path(temp)
    for n,data in payload.items():
        if n.startswith('Source/'):
            path=root/n[7:];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    for mode in ['AGA','RTG']:
        name='VK-Settings-'+mode
        binary=(R/'build'/name).read_bytes()
        payload[mode+'/'+name]=binary
        payload[mode+'/README.txt']=payload['README.txt']
        flags=['-DAGA_DIRECT_LOW=1','-DAGA_FIXED_C2P=1'] if mode=='AGA' else []
        args=['-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1',
              '-DPERF_PROFILE=1','-DSCENE_PROFILE=1','-DGROUND_FAST=1','-DMEMORY_PROFILE=1',
              '-DPERSIST_SETTINGS=1',*flags,'-Fhunkexe','-kick1hunks','-Iprototype',
              '-Iprototype/include','-Ivendor/kalms-c2p','-o',name,'prototype/vk_live_'+mode.lower()+'.s']
        subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),*args],cwd=root,check=True)
        assert (root/name).read_bytes()==binary
        for report,key in [('settings-'+mode.lower()+'-verification.json','binary_sha256'),
                           ('settings-'+mode.lower()+'-native.json','sha256')]:
            assert json.loads(payload['Verification/'+report])[key]==sha(binary)
        for report,key in [('settings-verification.json','sha256'),
                           ('settings-storage-verification.json','binary_sha256'),
                           ('settings-qualifying-verification.json','binary_sha256')]:
            records=json.loads(payload['Verification/'+report])
            entry=next(x for x in records if x.get('backend',x.get('mode'))==mode)
            assert entry[key]==sha(binary)
        commands.append('vasmm68k_mot '+' '.join(args))
payload['Source/BUILD.txt']=('From Source with vasm on PATH; prepared assets included:\n'+
    '\n'.join(commands)+'\nCPU tests require Python/Unicorn and binaries in build/.\n'+
    'Image parity tests additionally require the preserved display baseline executables.\n'+
    'Native tests require the separate FS-UAE/AROS environment described in emulation/README.md.\n').encode()
payload['SHA256SUMS.txt']=''.join(sha(d)+'  '+n+'\n' for n,d in sorted(payload.items())).encode()
out=R/'build/VK-Settings-AGA-RTG.zip'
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
(R/'analysis/settings-package-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
