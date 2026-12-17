"""Executed expansion instructions, not CPU cycle estimates."""
from pathlib import Path
import json
from unicorn import UC_HOOK_CODE
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
counts={}
for name in ['VK-Ground-RTG','VK-Compose-RTG']:
 g=Game(name);g.u.mem_write(g.res[2],bytes(range(256))*62+bytes(range(128)))
 g.u.reg_write(UC_M68K_REG_A0,g.res[2]);g.u.reg_write(UC_M68K_REG_A1,0xd00000)
 n=[0];hook=g.u.hook_add(UC_HOOK_CODE,lambda *args:n.__setitem__(0,n[0]+1))
 g.u.ctl_remove_cache(0,0x1000000);g.call(g.res[4]);g.u.hook_del(hook);counts[name]=n[0]
(R/'analysis/expand-instructions.json').write_text(json.dumps(dict(scope='Instruction counts, not hardware timings',counts=counts),indent=2)+'\n');print(counts)
