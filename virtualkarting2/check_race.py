from physics import Player
import struct,json
g=Player()
def field(slot,depth):
 records=[]
 for i in range(5):
  r=bytearray(64)
  # Lateral separation keeps this within passing range and outside contact.
  struct.pack_into('>6i',r,0,11,g.val(0xc070),g.val(0xc078)+(32<<16),g.val(0xc07c)+((depth if i==slot else 400)<<16),6800,125)
  records.append(bytes(r))
 return records
positions=[6]
for slot,depth in [(4,-50),(3,-50),(3,50),(4,50)]:
 positions.append(g.step(True,False,False,False,field(slot,depth))[11])
print(positions)
assert positions==[6,5,4,5,6]
laps=[]
for valid in (False,True):
 g=Player()
 g.put(0xc078,(45-256)<<20)
 g.put(0xc07c,(512-392)<<20)
 g.put(0x792c,2100)
 g.put(0x793c,13000000 if valid else 0)
 g.put(0x5e48,500)
 for t in range(5):g.step(True,False,False,False,None)
 laps.append([g.val(k) for k in (0x7920,0x792c,0x5e48)])
print(laps)
assert [r[0] for r in laps]==[0,1] and laps[1][2]>laps[0][2]
with open('race-tests.json','w') as f:json.dump(dict(synthetic_passes=positions,seeded_finish_line=laps),f,indent=2)
