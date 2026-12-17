"""Collect both resolution banks under one unchanged FS-UAE/AROS setup."""
from pathlib import Path
import os,subprocess,time,struct,json,sys,signal,hashlib
R=Path(__file__).resolve().parents[1];name=sys.argv[1];mode=name.rsplit('-',1)[1]
folder=R/'emulation/dh0'/name;folder.mkdir(exist_ok=True)
for n in ['performance.bin','render-costs.bin','display-costs.bin','scene-costs.bin','division-costs.bin','memory-layout.bin','display-returned.txt']:(folder/n).unlink(missing_ok=True)
env=dict(os.environ,LD_PRELOAD=str(R/'build/sdl_video_init_workaround.so'),VK_XRANDR='1',VK_TEST_FOLDER=name,VK_CAPTURE_SECONDS='5,12,19,26,30')
config='aros-030-rtg.fs-uae' if mode=='RTG' else 'aros-030-visible.fs-uae'
p=subprocess.Popen([str(R/'.venv/bin/python'),'tools/run_aros_display.py',name,config],cwd=R,env=env)
def key(k):subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','key',k],cwd=R,check=True)
try:
 time.sleep(7)
 info=subprocess.check_output(['xwininfo','-root','-tree'],env=dict(os.environ,DISPLAY=':99'),text=True)
 subprocess.run([str(R/'.venv/bin/python'),'tools/emulator_input.py','focus',next(l.split()[0] for l in info.splitlines() if 'FS-UAE' in l)],check=True)
 key('Return');time.sleep(3);key('Return');time.sleep(6);key('2');time.sleep(6);key('Escape')
 p.wait(timeout=20);assert p.returncode==0 and (folder/'display-returned.txt').exists()
 raw=(folder/'performance.bin').read_bytes();assert len(raw)==48 and raw[:4]==b'VKPF'
 words=struct.unpack('>11I',raw[4:]);assert words[0]==1
 report=dict(binary=name,sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),scope='FS-UAE/AROS timings, not a cycle-accurate match to user WinUAE',modes={})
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
 if name.startswith(('VK-Scene-','VK-Sampler-')):
  from read_scene_costs import decode
  report['scene-costs.bin']=decode(folder/'scene-costs.bin')
  report['division-costs.bin']=decode(folder/'division-costs.bin')
  for label in ['1x1','2x2']:
   assert sum(report['scene-costs.bin'][label+' '+v]['frames'] for v in ['perspective','overhead'])==report['modes'][label]['frames']
   assert report['division-costs.bin']['modes'][label]['paired_batches']==4
 if name.startswith('VK-Sampler-'):
  from read_memory_layout import decode as memory_decode
  report['memory-layout.bin']=memory_decode(folder/'memory-layout.bin')
  entries=report['memory-layout.bin']['entries']
  assert all(entries[k]['fast'] for k in ['renderer_code','ground_1x1_loop','ground_2x2_loop','chunky_buffer','scene_low_buffer','original_texture','translated_texture'])
  assert int(entries['scene_low_buffer']['address'],16)%4==0
  assert all(entries[k]['within_256byte_instruction_cache'] for k in ['ground_1x1_loop','ground_2x2_loop'])
  if mode=='AGA':
   assert entries['planar0']['chip'] and entries['planar1']['chip']
   assert entries['c2p_2x2_loop']['fast'] and entries['c2p_2x2_loop']['alignment_mod16']==0 and entries['c2p_2x2_loop']['within_256byte_instruction_cache']
 (R/'analysis'/('profile-'+name+'.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=8)
