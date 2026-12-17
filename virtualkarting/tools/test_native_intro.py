"""Native AROS title/race/credits/return/options quit, then Esc on startup title."""
from pathlib import Path
import hashlib,json,os,shutil,signal,struct,subprocess,sys,time
R=Path(__file__).resolve().parents[1];mode=sys.argv[1];assert mode in ['AGA','RTG']
name='VK-Intro-'+mode;folder=R/'emulation/dh0'/('Intro'+mode);folder.mkdir(exist_ok=True)
evidence=R/'analysis/intro-native'/mode;evidence.mkdir(parents=True,exist_ok=True)
if '--resume-esc' not in sys.argv:
    for n in ['vk-settings.0','vk-settings.1','vk-records.0','vk-records.1']:(folder/n).unlink(missing_ok=True)
def key(k):
    subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','key',k],cwd=R,check=True);time.sleep(.25)
report=dict(backend=mode,sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),launches=[])
stages=['options_quit','title_esc']
if '--resume-esc' in sys.argv:
    d=evidence/'options_quit'
    session=struct.unpack('>8i',(d/'session-status.bin').read_bytes())
    menus=struct.unpack('>8i',(d/'menu-status.bin').read_bytes())
    assert session[0]==5 and menus[4]==5 and session[5]==0 and session[6]>0
    assert (d/'display-returned.txt').exists()
    assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==report['sha256']
    report['launches'].append(dict(stage='options_quit',returned_to_DOS=True,session_status=session,menu_status=menus,settings_saved=True))
    stages=['title_esc']
for stage in stages:
    for n in ['session-status.bin','menu-status.bin','display-returned.txt']:(folder/n).unlink(missing_ok=True)
    captures='4,7,9,18,25,30,35,40,48' if stage=='options_quit' else '4,8,12'
    env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',
             VK_TEST_FOLDER=folder.name,VK_CAPTURE_SECONDS=captures)
    config='aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae'
    p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config],cwd=R,env=env)
    try:
        time.sleep(10 if stage=='options_quit' else 8)
        windows=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
        subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','focus',next(l.split()[0] for l in windows.splitlines() if 'FS-UAE' in l)],check=True)
        if stage=='options_quit':
            if mode=='AGA':key('Tab');key('Tab')
            key('m');key('Return');time.sleep(5);key('Return') # Race and flyover skip.
            time.sleep(4);key('2');time.sleep(4);key('m')
            for k in ['Right','Right','Return','Down','Down','Down','Down','Return']:key(k)
            if mode=='AGA':key('Tab');key('Tab')
            time.sleep(5);key('Down');key('Up');time.sleep(1);key('Return') # Credits -> options.
            key('Up');key('Return');time.sleep(2);key('Return') # Replay title -> options.
            key('Down');key('Down');time.sleep(1);key('Return') # Quit to WB.
        else:key('Escape')
        p.wait(timeout=45)
        assert p.returncode==0 and (folder/'display-returned.txt').exists(),(stage,'failed exit')
        session=struct.unpack('>8i',(folder/'session-status.bin').read_bytes())
        menus=struct.unpack('>8i',(folder/'menu-status.bin').read_bytes())
        assert session[0] in ([5] if stage=='options_quit' else [6,8]),(stage,session)
        if stage=='options_quit':assert menus[4]==5 and session[5]==0 and session[6]>0,(menus,session)
        settings=(folder/'vk-settings.0').read_bytes()
        assert len(settings)==40 and struct.unpack_from('>5I',settings,12)==(1,1,0,0,1)
        dest=evidence/stage;dest.mkdir(exist_ok=True)
        for path in folder.iterdir():
            if path.name.endswith('.bin') or path.name.startswith('vk-settings.') or path.name=='display-returned.txt':shutil.copyfile(path,dest/path.name)
        for when in map(int,captures.split(',')):shutil.copyfile(R/f'emulation/runtime/{name}-{when:02}.png',dest/f'{when:02}.png')
        item=dict(stage=stage,returned_to_DOS=True,session_status=session,menu_status=menus,settings_saved=True)
        report['launches'].append(item);print(item,flush=True)
    finally:
        if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
(R/f'analysis/intro-{mode.lower()}-native.json').write_text(json.dumps(report,indent=2)+'\n')
