"""Reduce backup by excluding immutable artwork, object images and track texture bank."""
from pathlib import Path
import shutil,subprocess,json,hashlib,struct
R=Path(__file__).resolve().parents[1];W=R/'work/flyover-small';P=W/'prototype';W.mkdir(exist_ok=True)
shutil.copytree(R/'work/filter-extra/prototype',P,dirs_exist_ok=True)
# Prepared renderer/assets remain exactly those of the accepted ExtraFilter build.
s=P/'live_flyover.s';old=s.read_text()
a='''        lea snapshot_chip,a0
        lea flyover_backup_chip,a1
        move.l #(snapshot_chip_end-snapshot_chip)/4-1,d0
        bsr flyover_copy
        lea snapshot_fast,a0
        lea flyover_backup_fast,a1
        move.l #(snapshot_fast_end-snapshot_fast)/4-1,d0
        bsr flyover_copy'''
b='''        ; Save mutable sprite controls plus conservative original-state ranges.
        ; Excluded: Chip artwork/audio banks and Fast h6/h7 object/track images.
        lea snapshot_h24,a0
        lea flyover_backup_controls,a1
        move.l #(snapshot_chip_end-snapshot_h24)/4-1,d0
        bsr flyover_copy
        lea snapshot_fast,a0
        lea flyover_backup_prefix,a1
        move.l #(snapshot_h6-snapshot_fast)/4-1,d0
        bsr flyover_copy
        lea snapshot_h8,a0
        lea flyover_backup_tail,a1
        move.l #(snapshot_fast_end-snapshot_h8)/4-1,d0
        bsr flyover_copy'''
assert a in old;new=old.replace(a,b)
a='''        lea flyover_backup_chip,a0
        lea snapshot_chip,a1
        move.l #(snapshot_chip_end-snapshot_chip)/4-1,d0
        bsr flyover_copy
        lea flyover_backup_fast,a0
        lea snapshot_fast,a1
        move.l #(snapshot_fast_end-snapshot_fast)/4-1,d0
        bsr flyover_copy'''
b='''        lea flyover_backup_controls,a0
        lea snapshot_h24,a1
        move.l #(snapshot_chip_end-snapshot_h24)/4-1,d0
        bsr flyover_copy
        lea flyover_backup_prefix,a0
        lea snapshot_fast,a1
        move.l #(snapshot_h6-snapshot_fast)/4-1,d0
        bsr flyover_copy
        lea flyover_backup_tail,a0
        lea snapshot_h8,a1
        move.l #(snapshot_fast_end-snapshot_h8)/4-1,d0
        bsr flyover_copy'''
assert a in new;new=new.replace(a,b).replace('flyover_backup_chip: ds.b snapshot_chip_end-snapshot_chip\nflyover_backup_fast: ds.b snapshot_fast_end-snapshot_fast','''flyover_backup_controls: ds.b snapshot_chip_end-snapshot_h24
flyover_backup_prefix: ds.b snapshot_h6-snapshot_fast
flyover_backup_tail: ds.b snapshot_fast_end-snapshot_h8''')
new=new.replace('; Development prelude: original track-specific camera script -> saved race.\n; This is not yet the original menu or a fresh-race initializer.','; Opening track script, then exact mutable-state restoration and fresh race.')
s.write_text(new)
flags=['FRESH_RACE','STARTUP_FLYOVER','NATIVE_SESSION','PERF_PROFILE','SCENE_PROFILE','GROUND_FAST','MEMORY_PROFILE','PERSIST_SETTINGS','NATIVE_PRESENTATION']
report={}
for backend,src,extra in [('AGA','vk_live_aga.s',['AGA_DIRECT_LOW','AGA_FIXED_C2P']),('RTG','vk_live_rtg.s',['RTG_VARIABLE']),('RTG-Test-320-256','vk_live_rtg.s',['RTG_VARIABLE','RTGV_NATIVE_TEST','RTGV_TEST_WIDTH=320','RTGV_TEST_HEIGHT=256','RTGD_AROS_TEST'])]:
 name='VK-FlySmall-'+backend
 cmd=['toolchain/vasm/vasmm68k_mot','-m68030']+['-D'+x+('' if '=' in x else '=1') for x in flags+extra]+['-Fhunkexe','-kick1hunks','-I'+str(P),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(P/src)]
 p=subprocess.run(cmd,cwd=R,check=True,text=True,capture_output=True);(R/f'analysis/flyover-small-sections-{backend}.txt').write_text(p.stdout)
 def sizes(path):
  b=path.read_bytes();n,f,l=struct.unpack_from('>3I',b,8);return [(x&0x3fffffff)*4 for x in struct.unpack_from('>'+str(l-f+1)+'I',b,20)]
 oldname='VK-Filter-'+backend;before=sizes(R/'build'/oldname);after=sizes(R/'build'/name)
 report[backend]={'name':name,'sha256':hashlib.sha256((R/'build'/name).read_bytes()).hexdigest(),'loaded_before':sum(before),'loaded_after':sum(after),'saved_bytes':sum(before)-sum(after),'backup_before':2019712,'backup_after':441032}
 # Add test-only exports to independent source trees, avoiding production API changes.
 padded_old=old.replace('        lea snapshot_main+$6a4e,a0','        rept 11\n        nop\n        endr\n        lea snapshot_main+$6a4e,a0',1).replace('        clr.b flyover_active','        rept 10\n        nop\n        endr\n        clr.b flyover_active',1)
 for variant,source in [('old',padded_old),('new',new)]:
  T=W/f'test-{variant}-{backend}';shutil.copytree(P,T,dirs_exist_ok=True)
  (T/'live_flyover.s').write_text(source+'''\n        section code,code
        dc.b 'VKFS'
        dc.l flyover_finish,race_frame1x1,live_clock_update,joystick_update
        dc.l snapshot_h6,snapshot_h8,snapshot_h24,resolution_requested
''')
  tc=cmd.copy();tc[tc.index('-I'+str(P))]='-I'+str(T);tc[tc.index('-o')+1]='build/VK-FS-'+variant+'-'+backend;tc[-1]=str(T/src)
  subprocess.run(tc,cwd=R,check=True,capture_output=True)
(R/'analysis/flyover-small-build.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
