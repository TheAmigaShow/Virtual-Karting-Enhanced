"""Exercise assembled audio producer and consumer independently of paint."""
from pathlib import Path
# Share the Exec request audit, with task locking and failure injection.
stub_source=Path('test_requests.py').read_text().split('put(keys,0xff000000)')[0]
stub_source=stub_source.replace('elif off==-474:', '''elif off in (-132,-138):pass
 elif off==-330:result=0xffffffff
 elif off==-474:''')
exec(stub_source)
begin,end,publish,consume,active,current,wakes,posts,played,drops,fallbacks=struct.unpack_from('>11I',code,code.index(b'V2HZ')+4)
def tick():
 u.reg_write(UC_M68K_REG_A6,EXEC)
 call(consume)
def post(period,volume):
 u.mem_write(hw+0xa6,struct.pack('>HH',period,volume))
 call(publish)
u.mem_write(active,b'\xff')
# Force repeated byte counter wraparound. No audio.device writes until
# a timer tick, including when the renderer calls the legacy update.
for batch in range(80):
 n=len(pervol)
 for j in range(8):post(300+j,20+j)
 call(update)
 assert len(pervol)==n
 for j in range(8):
  tick()
  assert pervol[-1]==(1,300+j,20+j)
assert rd(played)==rd(posts)==640 and rd(drops)==0
n=len(pervol);tick();assert len(pervol)==n
for j in range(13):post(500+j,44)
assert rd(drops)==5
for j in range(5,13):
 tick();assert pervol[-1]==(1,500+j,44)
# Different effect triggers during the same render batch survive.
for source,table in [(0xc83a,0xd116),(0xd6d6,0xd426)]:
 u.reg_write(UC_M68K_REG_A0,main+table)
 u.emu_start(rd(main+source+2),main+source+6,count=20)
 call(publish)
assert rd(effects)==0
for i,n in enumerate([48,1]):
 before=len(writes);tick()
 assert len(writes)==before+n and rd(effects)==i+1
tick();assert rd(effects)==2
u.mem_write(active,b'\0');call(close)
call(begin);assert rd(fallbacks)==1
u.mem_write(hw+0xa6,struct.pack('>HH',440,48));call(update)
assert (1,440,48) in pervol
call(end)
assert freed==[(CHIP,42724)]*2
print(binary.name,'batch, wrap, overflow, effects, signal failure fallback passed')
