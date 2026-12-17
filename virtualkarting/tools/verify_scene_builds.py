"""Run full gameplay parity with scene timers active and a synthetic timer.device."""
from pathlib import Path
import sys,struct,json
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import *
R=Path(__file__).resolve().parents[1]
backend=sys.argv[1]
# Reuse the established whole-game tests without altering preserved release tests.
source=(R/'tools'/('verify_planar_aga.py' if backend=='AGA' else 'verify_compose_rtg.py')).read_text()
source=source.replace("Game('VK-Compose-AGA')","Game('VK-Planar-AGA')").replace("g=Game('VK-Planar-AGA')","g=Game('VK-Scene-AGA')") if backend=='AGA' else source.replace("Game('VK-Ground-RTG')","Game('VK-Compose-RTG')").replace("g=Game('VK-Compose-RTG')","g=Game('VK-Scene-RTG')")
insert='''
OriginalGame=Game
class Game(OriginalGame):
 def __init__(self,name):
  self.instrument=False
  super().__init__(name)
  if name.startswith(('VK-Presentation','VK-Intro')):
   self.put(self.phase,0) # Presentation transitions have their own exact-art tests.
  if name.startswith('VK-Scene'):
   code=bytes(self.u.mem_read(0x10000,65536))
   self.spapi=struct.unpack_from('>23I',code,code.index(b'VKSP')+4)
   self.now=0
   self.put(self.spapi[9],0xe10000)
   def timer(u,pc,size,data):
    self.now+=17
    a=u.reg_read(UC_M68K_REG_A0)
    self.put(a,self.now//1000000);self.put(a+4,self.now%1000000)
    sp=u.reg_read(UC_M68K_REG_A7)
    u.reg_write(UC_M68K_REG_PC,struct.unpack('>I',u.mem_read(sp,4))[0]);u.reg_write(UC_M68K_REG_A7,sp+4)
   self.u.hook_add(UC_HOOK_CODE,timer,begin=0xe10000-66,end=0xe10000-66)
   if b'VKAC' in code:
    aligned=struct.unpack_from('>6I',code,code.index(b'VKAC')+4)
    self.put(4,0xe10000)
    def flush(u,pc,size,data):
     sp=u.reg_read(UC_M68K_REG_A7)
     u.reg_write(UC_M68K_REG_PC,struct.unpack('>I',u.mem_read(sp,4))[0]);u.reg_write(UC_M68K_REG_A7,sp+4)
    self.u.hook_add(UC_HOOK_CODE,flush,begin=0xe10000-636,end=0xe10000-636)
    super().call(aligned[0])
   self.instrument=True
 def call(self,pc):
  if self.instrument and pc==self.render:
   self.u.mem_write(self.spapi[8],b'\\1')
   super().call(self.spapi[7])
   self.u.mem_write(self.spapi[8],b'\\0')
  super().call(pc)
'''
pos=source.index("base=Game(");source=source[:pos]+insert+source[pos:]
source=source.replace("R/'build/VK-Planar-AGA'","R/'build/VK-Scene-AGA'").replace("R/'build/VK-Compose-RTG'","R/'build/VK-Scene-RTG'")
source=source.replace('analysis/planar-aga-verification.json','analysis/scene-aga-verification.json').replace('analysis/compose-rtg-verification.json','analysis/scene-rtg-verification.json')
if len(sys.argv)>2:
 source=source.replace('VK-Scene',sys.argv[2]).replace('analysis/scene-', 'analysis/'+sys.argv[2].removeprefix('VK-').lower()+'-')
exec(compile(source,__file__,'exec'))
