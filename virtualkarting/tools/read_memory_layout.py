"""Decode runtime TypeOfMem results and actual loaded hot-loop alignment."""
from pathlib import Path
import struct,json,sys
LABELS={1:'renderer_code',2:'ground_1x1_loop',3:'ground_2x2_loop',4:'chunky_buffer',5:'scene_low_buffer',6:'original_texture',7:'translated_texture',8:'c2p_2x2_loop',9:'planar0',10:'planar1'}
def decode(path):
 data=Path(path).read_bytes();assert data[:4]==b'VKMP'
 version,count,cache=struct.unpack_from('>3I',data,4);assert version==1 and len(data)==16+20*count
 report={'exec_cache_flags':hex(cache),'scope':'Actual loaded addresses and Exec memory types; cache flags do not prove cache timing emulation. Alignment is modulo 16 bytes.','entries':{}}
 for i in range(count):
  ident,addr,size,start,end=struct.unpack_from('>5I',data,16+20*i)
  e={'address':hex(addr),'size':size,'start_type':hex(start),'end_type':hex(end),'fast':bool(start&end&4),'chip':bool(start&end&2),'alignment_mod16':addr%16}
  if ident in [2,3,8]:e.update(cache_lines_16byte=(addr%16+size+15)//16,within_256byte_instruction_cache=(addr%16+size+15)//16<=16)
  report['entries'][LABELS[ident]]=e
 return report
if __name__=='__main__':
 for path in sys.argv[1:]:print(path);print(json.dumps(decode(path),indent=2))
