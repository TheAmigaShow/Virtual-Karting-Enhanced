"""Extract tagged UAE save-state blocks; preserve uploaded source unchanged."""
from pathlib import Path
import argparse,struct,zlib,json
p=argparse.ArgumentParser();p.add_argument('state');p.add_argument('--out',default='analysis/winuae-state');args=p.parse_args()
b=Path(args.state).read_bytes();out=Path(args.out);out.mkdir(parents=True,exist_ok=True);pos=0;chunks=[];counts={}
while pos+8<=len(b):
 tag=b[pos:pos+4].decode('ascii');size=struct.unpack_from('>I',b,pos+4)[0]
 assert size>=8 and pos+size<=len(b),(tag,size,pos)
 if size==8:
  chunks.append(dict(tag=tag,offset=pos,size=size));pos+=8;continue
 flags=struct.unpack_from('>I',b,pos+8)[0];data=b[pos+12:pos+size]
 if flags&1:
  length=struct.unpack_from('>I',data)[0];data=zlib.decompress(data[4:]);assert len(data)==length
 count=counts.get(tag,0);counts[tag]=count+1
 name=tag.strip()+('' if count==0 else '-'+str(count))+'.bin';(out/name).write_bytes(data)
 chunks.append(dict(tag=tag,offset=pos,size=size,flags=flags,decoded_bytes=len(data),file=name))
 pos+=size+4-size%4
assert pos==len(b),(pos,len(b))
(out/'chunks.json').write_text(json.dumps(chunks,indent=2)+'\n')
print(json.dumps(chunks,indent=2))
