from pathlib import Path
import struct
root=Path('original/VirtualKarting2AGACD/data')
data=['        section circuit_data,data','circuits:']
payload=[]
for disk in (1,2):
 folder=root/f'VK2_Tracksdisk{disk}'
 assert (folder/'GRP').stat().st_size==576
 payload.append(f"group{disk}: incbin '{folder}/GRP'")
 for n in range(3):
  i=3*(disk-1)+n
  packed=bytearray((folder/f'Track{n}').read_bytes())
  assert int.from_bytes(packed[-4:-1],'big')==615828 and len(packed)%4==0
  struct.pack_into('>I',packed,0,len(packed))
  Path(f'build/track{i}.pp').write_bytes(packed)
  bank=(folder/f'O{n}H').read_bytes()
  assert len(bank)%2==0 and len(bank)<=0xe000
  assert (folder/f'MP{n}').stat().st_size==4096
  data.append(f'        dc.l pp{i},map{i},bank{i},{len(bank)//2}')
  payload.extend(['        cnop 0,4',f"pp{i}: incbin 'build/track{i}.pp'",f"map{i}: incbin '{folder}/MP{n}'",f"bank{i}: incbin '{folder}/O{n}H'"])
payload.append('low_banks:')
for i,f in enumerate(sorted(root.rglob('O?L'))):
 n=f.stat().st_size
 assert 40<n<=0xe000 and not n%2
 payload.append(f'        dc.l slow{i},{n//2}')
for i,f in enumerate(sorted(root.rglob('O?L'))):payload.append(f"slow{i}: incbin '{f}'")
Path('native/circuits.s').write_text('\n'.join(data+payload+['        section code,code'])+'\n')
scripts=sorted(root.rglob('FS?'))
assert len(scripts)==6
out=['        section flights,data','scripts:']
for i,f in enumerate(scripts):out.append(f'        dc.l flight{i},{f.stat().st_size}')
for i,f in enumerate(scripts):out.append(f"flight{i}: incbin '{f}'")
Path('native/scripts.s').write_text('\n'.join(out+['        section code,code'])+'\n')
