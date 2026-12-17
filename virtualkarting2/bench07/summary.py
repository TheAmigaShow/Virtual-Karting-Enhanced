from pathlib import Path
import struct,statistics as st
def pooled(names):
 data={}
 for name in names:
  b=Path('bench07/'+name+'.bin').read_bytes()
  hz,=struct.unpack_from('>I',b);p=4
  while p<len(b):
   w,h,f,low,n=struct.unpack_from('>5I',b,p);p+=20
   bucket=data.setdefault((w,h,f,low),[])
   bucket.extend(struct.unpack_from('>I',b,p+16*i+12)[0]*1000/hz for i in range(n));p+=16*n
  assert p==len(b)
 return {k:st.median(vals) for k,vals in data.items()}
a=pooled(['old2','old3']);b=pooled(['new2','new3'])
print('''# Virtual Karting II Enhanced RTG • Preview 07

These are median rendering times in milliseconds per frame. Lower is better.
Savings are the percentage of Preview 06 rendering time removed.

FS-UAE emulated a 68030 A4000 with AROS. An instrumented build called the
assembled renderer on two frozen views of the second circuit, after 36
simulation steps and at flyover tick 200. Each view and pixel size received
two warm-up frames per run. Two isolated passes ran in opposite build order.
ReadEClock timed 28 frames per case at 320 pixels wide, 24 at 640, 18 at
1280 and 14 at 1920, pooled across both passes.

The timed region includes scene and overlay drawing. It excludes the RTG
upload, game simulation, audio, frame pacing and requester. Host scheduling
affects the results. These figures cannot predict WinUAE or hardware FPS.
The 320 × 200 renderer is unchanged and serves as a noise check.
''')
for f in [0,1]:
 print('## '+['Driving','Opening flyover'][f])
 print('''
| Resolution | 1×1 P06 | 1×1 P07 | Saved | 2×2 P06 | 2×2 P07 | Saved |
|---|---:|---:|---:|---:|---:|---:|''')
 for w,h,fly,low in a:
  if f!=fly or low:continue
  row=f'| {w} × {h} |'
  for l in (0,1):
   k=(w,h,f,l)
   x,y=a[k],b[k]
   gain='control' if h==200 else f'{100*(1-y/x):.1f}%'
   row+=f' {x:.2f} | {y:.2f} | {gain} |'
  print(row)
 print()
print('''## Image checks

The assembled 06 and 07 programs produced identical indexed pixels in all
35 comparisons. Checks covered a menu, driving and flyover at both pixel
sizes for 320 × 240, 320 × 256, 640 × 480, 641 × 481, 854 × 480,
1280 × 720 and 1920 × 1080. Allocation guards remained intact.
The AGA executable is byte-identical to Preview 06.

The sky reuses repeated rows within each frame at widths divisible by 16.
The original sampler handles other widths. Ground sampling uses a signed
68020+ bit-field extraction in the full-detail and mipmapped spans.
The new loops retain the original fixed-point projection and filtering.
''')
