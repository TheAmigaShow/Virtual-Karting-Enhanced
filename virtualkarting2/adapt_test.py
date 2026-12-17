from pathlib import Path
s=Path('../virtualkarting/tools/verify_audio_requests.py').read_text()
s=s[:s.index('R=Path')] + '''import sys
R=Path.cwd()
binary=R/'build'/('VK2-'+sys.argv[1])
u,b=load_hunks(binary,memory_size=0x1000000)
u.mem_unmap(0xbfd000,0x3000);u.mem_unmap(0xdff000,0x1000)
code=bytes(u.mem_read(b[0],65536))
setup,step,paint,main,dst,keys,res,config,reset,handler,tab=struct.unpack_from('>11I',code,code.index(b'V2TK')+4)
choice,samples,phase,impact,bestlap,hazard=struct.unpack_from('>6I',code,code.index(b'V2AU')+4)
status,updates,effects,pending,hw,op,update,close=struct.unpack_from('>8I',code,code.index(b'VKAU')+4)
''' +s[s.index('EXEC='):]
s=s.replace('from cpu_hunks import load_hunks','from scenery import load_hunks')
i=s.index('# Execute actual')
j=s.index(' n=len(writes)')
s=s[:i]+'''put(keys,0xff000000)
for i in range(30):
 call(step);call(update)
assert len(set(p for unit,p,v in pervol if unit==1 and v>0))>5
# Simulate actual contact through the original collision branch.
for source,table,count in [(0xceaa,0xd0c6,4),(0xc83a,0xd116,48),(0xd6d6,0xd426,1)]:
 hook=rd(main+source+2)
 if source==0xceaa:
  u.mem_write(main+0x795e,b'\\xff')
  call(main+0xce3c)
 else:
  u.reg_write(UC_M68K_REG_A0,main+table)
  u.emu_start(hook,main+source+6,count=20)
 assert u.mem_read(pending,1)==b'\\xff'
'''+s[j:]
s=s[:s.index('(R/f"analysis')]+'''(R/'analysis'/(binary.name+'-requests.json')).write_text(json.dumps(report,indent=2))
print(report)
'''
Path('test_requests.py').write_text(s)
