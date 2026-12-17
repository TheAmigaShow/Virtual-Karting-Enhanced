from scenery import *
u,b=load_hunks(root/'VK2')
for i in (0,20,21,22,23,24,25):
 data=bytes(u.mem_read(b[i],Path('h'+str(i)).stat().st_size))
 for k in (5,21,22,23,24,25):
  hits=[(hex(j-2)[2:]+':'+hex(int.from_bytes(data[j:j+4],'big')-b[k])[2:]) for j in range(0,len(data),2) if b[k]<=int.from_bytes(data[j:j+4],'big')<b[k]+Path('h'+str(k)).stat().st_size]
  if hits:print(i,k,len(hits),' '.join(hits[:26]))
