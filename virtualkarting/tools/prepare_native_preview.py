"""Save a reproducible captured camera, flat background, trig table and texture."""
from pathlib import Path
import struct,json
R=Path(__file__).resolve().parents[1]
mem=(R/'emulation/runtime/game-memory.bin').read_bytes()
info=json.loads((R/'analysis/captured-preview-result.json').read_text())
frame=(R/'build/captured-preview-1x1.chunky').read_bytes()
background=bytes(frame[(199-y)*320] for y in range(200))
state=struct.pack('>5I',*(v&0xffffffff for v in info['camera']))+background+b'\0'*4
assert len(state)==0xe0
state+=mem[info['table_address']:info['table_address']+0x4000]
state+=mem[info['source_address']:info['source_address']+0x90000]
assert len(state)==0x940e0
(R/'build/preview.state').write_bytes(state)
