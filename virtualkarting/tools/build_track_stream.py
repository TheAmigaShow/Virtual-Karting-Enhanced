"""Load selected track, class resources and mipmaps beside both game payloads."""
from pathlib import Path
import shutil,struct,subprocess,json,hashlib,re
R=Path(__file__).resolve().parents[1];W=R/'work/track-stream';P=W/'prototype';W.mkdir(exist_ok=True)
shutil.copytree(R/'work/flyover-small/prototype',P,dirs_exist_ok=True)
def checksum(b):
 v=0;n=len(b)//4*4
 for (x,) in struct.iter_unpack('>I',b[:n]):v=((v<<1)|(v>>31))&0xffffffff;v^=x
 for x in b[n:]:v=((v<<1)|(v>>31))&0xffffffff;v^=x
 return v
blob=bytearray(304);blocks={}
def add(name,b):
 while len(blob)%4:blob.append(0)
 d=(len(blob),len(b),checksum(b));blob.extend(b);blocks[name]={'offset':d[0],'bytes':d[1],'checksum':d[2]};return d
entries=[]
for t in range(3):
 track=add(f'track{t}',(R/f'build/session-track-{t}.bin').read_bytes());assert track[1]==0x95180
 mip=add(f'mip{t}',(R/f'work/filter-extra/track-{t}.mips').read_bytes());assert mip[1]==174080
 for c in range(2):
  ai=add(f'ai{t}_{c}',(R/f'build/session-ai-{t}-{c}.bin').read_bytes())
  route=add(f'route{t}_{c}',(R/f'build/session-route-{t}-{c}.bin').read_bytes())
  entries.append(track+mip+ai+route)
header=struct.pack('>4I',0x564b5444,1,6,len(blob));blob[:16]=header
for i,e in enumerate(entries):blob[16+i*48:16+(i+1)*48]=struct.pack('>12I',*e)
(R/'build/VK-Tracks.dat').write_bytes(blob)
pal=(R/'build/menu-0.rgb').read_bytes();black=min(range(256),key=lambda x:sum(pal[x*3:x*3+3]))
meta=f'TRACK_FILE_BYTES equ {len(blob)}\nTRACK_MENU_BLACK equ {black}\n        section track_data,data\ntrack_expected_header: dc.l $564b5444,1,6,TRACK_FILE_BYTES\ntrack_expected_entries:\n'
meta+='\n'.join('        dc.l '+','.join(f'${x:x}' for x in e) for e in entries)+'\n';(W/'metadata.i').write_text(meta)
# Runtime source remains hand-maintained beside this builder.
p=W/'track_loader.s';s=p.read_text();s=s.replace("; Load one track/class", "; Load one track/class",1)
if "include 'work/track-stream/metadata.i'" not in s:s="        include 'work/track-stream/metadata.i'\n"+s
s=s.replace('moveq #TRACK_MENU_BLACK,d3','move.l #TRACK_MENU_BLACK,d3');p.write_text(s)
# Keep only menu assets resident. The active original h7/h8/h18 regions already exist.
s=(R/'build/session_assets.i').read_text();start=s.index('session_menu_0:');end=s.index('session_track_table:')
(W/'session_assets.i').write_text('        section session_assets,data\n'+s[start:end])
p=P/'native_session.s';s=p.read_text();s=s.replace("include 'build/session_assets.i'","include 'work/track-stream/session_assets.i'\n        include 'work/track-stream/track_loader.s'")
a=s.index('        move.l session_track,d0\n',s.index('session_load_track:'));b=s.index('        lea snapshot_h8,a0',a)
s=s[:a]+'''        bsr track_resource_load
        tst.l d0
        bne .load_failed
        move.l session_track,snapshot_main+$7618
'''+s[b:]
a=s.index('        move.l session_track,d0\n',s.index('.relocate_ai:'));b=s.index('        clr.l low_texture_source',a)
s=s[:a]+s[b:]
s=s.replace('        move.l 8(a2),a0\n        move.l 12(a2),d0\n        lea snapshot_h18+16,a1\n        bsr session_copy_bytes\n','',1)
# Inspect exact tail before adding success status and failure exit.
a=s.index('session_load_track:');b=s.index('\nsession_',a+10);tail=s[a:b]
needle='        movem.l (sp)+,d2-d7/a2-a6\n        rts'
assert needle in tail
replacement='''        move.l session_track,track_loaded
        move.l #1,track_ready
        moveq #0,d0
.load_failed:
        movem.l (sp)+,d2-d7/a2-a6
        tst.l d0
        rts'''
s=s[:a]+tail.replace(needle,replacement)+s[b:]
s=s.replace('        bsr session_load_track\n        bsr fresh_race_begin','''        bsr session_load_track
        tst.l d0
        beq .loaded
        clr.l session_phase
        move.l #-1,session_menu_drawn
        bra .draw
.loaded:
        bsr fresh_race_begin''',1)
s=s.replace('.draw_done:\n        moveq #1,d0','.draw_done:\n        bsr track_error_draw\n        moveq #1,d0',1);p.write_text(s)
p=P/'mipmap.s';s=p.read_text().replace('mip_texture: dc.l mip_track_0','mip_texture: dc.l mip_buffer').replace("        include 'work/filter-extra/assets.i'","        section mip_assets,bss\nmip_buffer: ds.b 174080")
assert 'mip_track_0' not in s;p.write_text(s)
flags=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION'];report={}
for backend,src,extra in [('AGA','vk_live_aga.s',['AGA_DIRECT_LOW','AGA_FIXED_C2P']),('RTG','vk_live_rtg.s',['RTG_VARIABLE']),('RTG-Test-320-200','vk_live_rtg.s',['RTG_VARIABLE','RTGV_NATIVE_TEST','RTGV_TEST_WIDTH=320','RTGV_TEST_HEIGHT=200','RTGD_AROS_TEST']),('RTG-Test-320-256','vk_live_rtg.s',['RTG_VARIABLE','RTGV_NATIVE_TEST','RTGV_TEST_WIDTH=320','RTGV_TEST_HEIGHT=256','RTGD_AROS_TEST'])]:
 name='VK-TrackStream-'+backend
 cmd=['toolchain/vasm/vasmm68k_mot','-m68030']+['-D'+x+('' if '=' in x else '=1') for x in flags+extra]+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(P/src)]
 result=subprocess.run(cmd,cwd=R,check=True,text=True,capture_output=True);(R/f'analysis/track-stream-sections-{backend}.txt').write_text(result.stdout)
 def size(path):
  b=path.read_bytes();n,f,l=struct.unpack_from('>3I',b,8);return sum((x&0x3fffffff)*4 for x in struct.unpack_from('>'+str(l-f+1)+'I',b,20))
 oldname='VK-FlySmall-'+('RTG' if backend.startswith('RTG') else 'AGA');before=size(R/'build'/oldname);after=size(R/'build'/name)
 report[backend]={'name':name,'sha256':hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),'loaded_before':before,'loaded_after':after,'saved_bytes':before-after,'file_bytes':(R/'build'/name).stat().st_size}
report['data']={'name':'VK-Tracks.dat','bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest(),'blocks':blocks,'entries':entries}
(R/'analysis/track-stream-build.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='data'},indent=2));print('data bytes',len(blob))
