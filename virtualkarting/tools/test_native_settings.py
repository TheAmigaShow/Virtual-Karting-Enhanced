"""Actual AROS save/relaunch, corrupt-slot fallback, gameplay and reset, both displays."""
from pathlib import Path
import hashlib,json,os,shutil,signal,struct,subprocess,sys,time

R=Path(__file__).resolve().parents[1]
mode=sys.argv[1]
assert mode in ['AGA','RTG']
name='VK-Settings-'+mode
folder=R/'emulation/dh0'/('Settings'+mode)
folder.mkdir(exist_ok=True)
evidence=R/'analysis/settings-native'/mode
evidence.mkdir(parents=True,exist_ok=True)
for path in folder.glob('*.bin'):path.unlink()
for path in folder.glob('vk-settings.*'):path.unlink()
def encoded(values,generation):
    head=b'VKST'+struct.pack('>7I',1,generation,*values)
    checksum=0x9e3779b9
    for word in struct.unpack('>8I',head):
        checksum=(((checksum<<5)|(checksum>>27))&0xffffffff)^word
    return head+struct.pack('>2I',checksum,0)
def key(*args):
    subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py',*args],cwd=R,check=True)
def press(k):key('key',k);time.sleep(.3)
report=dict(backend=mode,sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),launches=[])
saved=encoded((2,0,1,1,1),1)
corrupt=encoded((0,1,0,0,0),2)[:23]
for stage in ['save','reload','reset']:
    if stage=='reload':(folder/'vk-settings.1').write_bytes(corrupt)
    for filename in ['session-status.bin','menu-status.bin','performance.bin','display-returned.txt']:
        (folder/filename).unlink(missing_ok=True)
    env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',
             VK_TEST_FOLDER=folder.name,VK_CAPTURE_SECONDS='5,12,18,24')
    config='aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae'
    p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config],cwd=R,env=env)
    try:
        time.sleep(7)
        windows=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
        key('focus',next(l.split()[0] for l in windows.splitlines() if 'FS-UAE' in l))
        if stage=='save':
            for k in ['Right','Return','Left','Return', # Kart 100cc
                      'Right','Right','Return','Right','Return', # Expert track
                      'Left','Return','Right','Down','Right','2']:press(k)
            time.sleep(2)
        elif stage=='reload':
            press('Return');time.sleep(3);press('Return');time.sleep(7)
        else:
            for k in ['Right','Right','Return','r']:press(k)
            time.sleep(5)
        press('Escape')
        p.wait(timeout=30)
        assert p.returncode==0 and (folder/'display-returned.txt').exists(),(stage,'Esc failed')
        session=struct.unpack('>8i',(folder/'session-status.bin').read_bytes())
        menus=struct.unpack('>8i',(folder/'menu-status.bin').read_bytes())
        assert (folder/'vk-settings.0').read_bytes()==saved,(stage,'first save')
        if stage=='save':
            assert not (folder/'vk-settings.1').exists()
        elif stage=='reload':
            assert session[1:3]==(2,0) and menus[2:4]==(1,1),(session,menus)
            assert (folder/'vk-settings.1').read_bytes()==corrupt,'unchanged preferences rewritten'
            raw=(folder/'performance.bin').read_bytes()
            counts=struct.unpack_from('>I',raw,8)[0],struct.unpack_from('>I',raw,28)[0]
            assert counts[0]==0 and counts[1]>20,counts
        else:
            assert session[1:3]==(1,1) and menus[2:4]==(0,0),(session,menus)
            assert (folder/'vk-settings.1').read_bytes()==encoded((1,1,0,0,0),2)
        dest=evidence/stage;dest.mkdir(exist_ok=True)
        for path in folder.iterdir():
            if path.name.endswith('.bin') or path.name.startswith('vk-settings.') or path.name=='display-returned.txt':
                shutil.copyfile(path,dest/path.name)
        for when in [5,12,18,24]:
            shutil.copyfile(R/f'emulation/runtime/{name}-{when:02}.png',dest/f'{when:02}.png')
        item=dict(stage=stage,returned_to_DOS=True,session_status=session,menu_status=menus)
        if stage=='reload':item['rendered_frames_1x1_2x2']=counts
        report['launches'].append(item)
        print(item,flush=True)
    finally:
        if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
(R/f'analysis/settings-{mode.lower()}-native.json').write_text(json.dumps(report,indent=2)+'\n')
