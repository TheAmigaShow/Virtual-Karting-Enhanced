"""Collect both resolution banks under one unchanged FS-UAE/AROS setup."""
from pathlib import Path
import os,subprocess,time,struct,json,sys,signal,hashlib
R=Path(__file__).resolve().parents[1];name=sys.argv[1];mode=name.rsplit('-',1)[1]
folder=R/'emulation/dh0'/name;folder.mkdir(exist_ok=True)
for n in ['performance.bin','render-costs.bin','display-costs.bin','display-returned.txt','impact-probe.bin']:(folder/n).unlink(missing_ok=True)
env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',VK_TEST_FOLDER=name,VK_CAPTURE_SECONDS='5,12,19,26,30')
config='aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae'
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config],cwd=R,env=env)
def key(k):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','key',k],cwd=R,check=True)
try:
 time.sleep(7)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l)],check=True)
 key('Return');time.sleep(3);key('Return');subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','down','Up'],cwd=R,check=True);time.sleep(6);key('2');time.sleep(6);subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','up','Up'],cwd=R,check=True);key('Escape')
 p.wait(timeout=20);assert p.returncode==0 and (folder/'display-returned.txt').exists()
 probe=(folder/'impact-probe.bin').read_bytes();assert probe[:4]==b'VKIP' and len(probe)==12
 version,skipped=struct.unpack('>2I',probe[4:]);assert version==1 and skipped>0,skipped
 print('Impact queues suppressed:',skipped,flush=True)
 raw=(folder/'performance.bin').read_bytes();assert len(raw)==48 and raw[:4]==b'VKPF'
 words=struct.unpack('>11I',raw[4:]);assert words[0]==1
 report=dict(binary=name,sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),scope='Native diagnostic with Up held through collisions; timing not comparable with prior runs',impact_sound_queues_suppressed=skipped,modes={})
 for i,label in enumerate(['1x1','2x2']):
  count,*totals=words[1+i*5:6+i*5];assert count>20,(label,count)
  report['modes'][label]=dict(frames=count,average_ms=dict(zip(['render','audio_palette','conversion_upload','presentation_wait'],[t/count/1000 for t in totals])))
 for filename,magic,stride,labels in [
  ('render-costs.bin',b'VKPR',6,['simulation_preparation','scene','expansion','chunky_overlays','results_trace']),
  ('display-costs.bin',b'VKPC',3,['conversion_upload','planar_overlays'])]:
  path=folder/filename
  if not path.exists():continue
  raw=path.read_bytes();assert raw[:4]==magic and len(raw)==8+stride*8
  words=struct.unpack('>'+str(1+stride*2)+'I',raw[4:]);assert words[0]==1
  report[filename]={}
  for i,label in enumerate(['1x1','2x2']):
   count,*totals=words[1+i*stride:1+(i+1)*stride]
   assert count==report['modes'][label]['frames']
   report[filename][label]=dict(frames=count,average_ms=dict(zip(labels,[t/count/1000 for t in totals])))
 (R/'analysis'/('profile-'+name+'.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
