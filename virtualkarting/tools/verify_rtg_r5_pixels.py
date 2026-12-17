"""Compare cached assembly spans against scalar output, including wide/odd modes."""
from pathlib import Path
import subprocess
R=Path(__file__).resolve().parents[1]
for kind in ['scene','affine']:
 source=(R/f'prototype/rtg_{kind}_test.s').read_text()
 source=source.replace('        include', '        dc.l rtg_native_texture\n        include',1)
 asm=R/f'work/rtg-r5-{kind}.s';hunk=asm.with_suffix('.hunk');asm.write_text(source)
 subprocess.run(['toolchain/vasm/vasmm68k_mot','-quiet','-m68030','-Fhunkexe','-o',str(hunk),str(asm)],cwd=R,check=True)
 s=(R/f'tools/verify_rtg_{"scene_68030" if kind=="scene" else "affine"}.py').read_text()
 s=s.replace(f"R/'build/rtg_{kind}.hunk'",repr(str(hunk)))
 # load_hunks accepts Path, not string
 s=s.replace('load_hunks('+repr(str(hunk)), 'load_hunks(Path('+repr(str(hunk))+')')
 if kind=='scene':
  s=s.replace('U=C.c_ubyte;', "u.mem_write(0x900000,bytes(lut[x] for x in tex))\ncachevar=struct.unpack('>I',u.mem_read(b[0]+20,4))[0];u.mem_write(cachevar,struct.pack('>I',0x900000))\nU=C.c_ubyte;")
  s=s.replace('(854,480,2,', '(640,480,1,(0,123456,765432,7000,0),2),(1280,720,2,(12,-345678,789012,14000,1023),2),(641,481,2,(12,-345678,789012,14000,1023),2),(854,480,2,')
 else:
  s=s.replace('def div(a,b):', "u.mem_write(0x900000,bytes(lut[x] for x in tex))\ncachevar=struct.unpack('>I',u.mem_read(b[0]+8,4))[0];u.mem_write(cachevar,struct.pack('>I',0x900000))\ndef div(a,b):")
 s=s.replace('analysis/rtg-', 'analysis/rtg-r5-cached-')
 exec(compile(s,str(R/'tools'/f'generated-{kind}.py'),'exec'),{'__file__':str(R/'tools'/f'generated-{kind}.py')})
