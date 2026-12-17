"""Compare compact object scaling to the original-resolution independent oracle."""
from pathlib import Path
import subprocess
R=Path(__file__).resolve().parents[1]
(R/'work/low-scaler.s').write_text("        dc.l scale_legacy,scale_low_topdown_mapped\n        include 'scaler1x1.s'\n")
subprocess.run([str(R/'toolchain/vasm/vasmm68k_mot'),'-quiet','-m68030','-Fhunkexe','-kick1hunks','-Iprototype','-o','build/low-scaler.hunk','work/low-scaler.s'],cwd=R,check=True)
s=(R/'tools/verify_race_scaler.py').read_text().replace('build/scaler1x1.hunk','build/low-scaler.hunk')
s=s.replace('def run(u,entry,p,old=False):','def run(u,entry,p,old=False):\n u.mem_write(0x300000,bytes(range(256)));u.reg_write(UC_M68K_REG_A2,0x300000)')
s=s.replace("  assert high==oracle(params,2)",'''  old=oracle(params,1)[GUARD:]
  expected=b''.join(old[y*256+48:y*256+208] for y in reversed(range(100)))
  assert high[GUARD:GUARD+16000]==expected
  assert high[GUARD+16000:]==blank[GUARD+16000:]''')
s=s.replace('race-scaler-verification.json','low-scaler-verification.json').replace("'full_resolution_oracle'","'compact_resolution_oracle'")
exec(compile(s,'verify_low_scaler','exec'),{'__file__':str(R/'tools/verify_race_scaler.py')})
