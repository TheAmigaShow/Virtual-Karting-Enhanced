from driving import Player,image,keys
from hashlib import sha256
import json
def run(track,fast,keys,n=64):
 g=Player(track,fast)
 for t in range(n):
  s=g.step(*keys(t))
  assert 1<=s[9]<=7 and 1<=s[11]<=6
  assert s[12]==2999-t-1
 return g
def controls(index):
 return lambda t:tuple(i in index for i in range(4))
tests={}
for name,k in [('gas',[0]),('coast',[]),('brake',[1]),('left',[0,2]),('right',[0,3])]:
 g=run(1,True,controls(k))
 s=g.state()
 tests[name]=dict(speed=s[7]//73,velocity=s[7],rpm=s[8],gear=s[9],steering=s[10],heading=s[5],x=s[0],y=s[1])
assert tests['gas']['velocity']>tests['coast']['velocity']>tests['brake']['velocity']
assert tests['left']['x']<tests['gas']['x']<tests['right']['x']
assert tests['left']['heading']!=tests['right']['heading']
print(tests)
frames={}
for i in range(6):
 for fast in [True,False]:
  g=run(i,fast,controls([0]))
  frames[str(i)+('H' if fast else 'L')]=sha256(image(g)).hexdigest()
assert len(set(frames.values()))==12
assert run(1,True,keys,320).state()==run(1,True,keys,320).state()
with open('player-tests.json','w') as f:json.dump(dict(inputs=tests,frames=frames,repeat_end_state=True),f,indent=2)
