"""Verify the embedded five-MOD bank and its recovered original selection sites."""
import hashlib,json,re,struct
from pathlib import Path
R=Path(__file__).resolve().parents[1]
bank=(R/'analysis/unpacked.hunk09.bin').read_bytes()
snapshot=(R/'build/snapshot_chip.bin').read_bytes()
offset=int(re.search(r'snapshot_h9 equ snapshot_chip\+\$([0-9a-f]+)',(R/'build/live_snapshot.i').read_text())[1],16)
assert snapshot[offset:offset+len(bank)]==bank
main=(R/'analysis/unpacked.hunk00.bin').read_bytes()
spec=[('menu_0',0x18b34,0xf4c),('menu_1',0x211dc,0xf64),('menu_2',0xf88a,0xf7c),
 ('qualifying_flyover',0,0x5dc6),('race_flyover',0x6d60,0x5dde)]
report=[]
for role,start,operand in spec:
 assert struct.unpack_from('>I',main,operand)[0]==start
 mod=bank[start:];assert mod[1080:1084]==b'M.K.' and 0<mod[950]<=128
 patterns=max(mod[952:1080])+1;sample_start=1084+1024*patterns
 sizes=[struct.unpack_from('>H',mod,42+i*30)[0]*2 for i in range(31)]
 length=sample_start+sum(sizes);mod=mod[:length]
 assert all(mod[45+i*30]<=64 and mod[44+i*30]<=15 for i in range(31))
 effects=set();notes=0
 for pos in range(1084,sample_start,4):
  a,b,c,d=mod[pos:pos+4];sample=(a&0xf0)|(c>>4)
  assert sample<=31
  if (a&15)*256+b:notes+=1
  if c&15 or d:effects.add((c&15,d))
 report.append(dict(role=role,title=mod[:20].split(b'\0')[0].decode(),offset=start,bytes=length,
  patterns=patterns,positions=mod[950],notes=notes,sha256=hashlib.sha256(mod).hexdigest(),
  effects=sorted(effects),selection_operand=hex(operand)))
assert sum(x['bytes'] for x in report)==len(bank)==174980
assert max(x['bytes'] for x in report)==39336
(R/'analysis/music-assets-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print([(x['role'],x['title'],x['bytes']) for x in report])
