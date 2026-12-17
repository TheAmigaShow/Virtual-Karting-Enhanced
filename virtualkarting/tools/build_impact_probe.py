"""Diagnostic-only: suppress collision sample queue, retain all physics/rendering."""
from pathlib import Path
import shutil,subprocess,json,hashlib
R=Path(__file__).resolve().parents[1];folder=R/'work/impact-probe/prototype';folder.mkdir(parents=True,exist_ok=True)
shutil.copytree(R/'prototype',folder,dirs_exist_ok=True)
p=folder/'native_audio.s';s=p.read_text();needle='''        clr.b audio_effect_pending
        tst.l d6
        beq .done
        bsr native_audio_stop_effect''';assert s.count(needle)==1
s=s.replace(needle,'''        clr.b audio_effect_pending
        cmp.l #snapshot_main+$9470,audio_effect_table
        bne .not_impact_probe
        addq.l #1,impact_probe_skipped
        bra .done
.not_impact_probe:
        tst.l d6
        beq .done
        bsr native_audio_stop_effect''')
s+='''
        section code,code
impact_probe_write:
        movem.l d0-d3,-(sp)
        move.l #impact_probe_name,d1
        move.l #impact_probe_report,d2
        moveq #12,d3
        bsr profile_write_block
        movem.l (sp)+,d0-d3
        rts
impact_probe_name: dc.b 'PROGDIR:impact-probe.bin',0
        even
impact_probe_report: dc.b 'VKIP'
        dc.l 1
impact_probe_skipped: dc.l 0
''';p.write_text(s)
p=folder/'live_race_adapter.s';s=p.read_text().replace('        bsr session_write_status','        bsr impact_probe_write\n        bsr session_write_status');assert 'bsr impact_probe_write' in s;p.write_text(s)
report=[]
for mode in ['AGA','RTG']:
 name='VK-ImpactProbe-'+mode
 subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-DFRESH_RACE=1','-DSTARTUP_FLYOVER=1','-DNATIVE_SESSION=1','-DPERF_PROFILE=1',*(['-DAGA_DIRECT_LOW=1'] if mode=='AGA' else []),'-Fhunkexe','-kick1hunks','-I'+str(folder),'-Iprototype/include','-Ivendor/kalms-c2p','-o','build/'+name,str(folder/('vk_live_'+mode.lower()+'.s'))],cwd=R,check=True)
 report.append(dict(name=name,sha256=hashlib.sha256((R/'build'/name).read_bytes()).hexdigest()))
(R/'analysis/impact-probe-builds.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
