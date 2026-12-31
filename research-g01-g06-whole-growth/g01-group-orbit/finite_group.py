from group_orbit import *
def det(m):return dot(m[0],cross(m[1],m[2]))
def mul(a,b):return tuple(tuple(dot(x,y) for y in zip(*b)) for x in a)
I=((1,0,0),(0,1,0),(0,0,1))
G=set()
for perm in itertools.permutations(range(3)):
 for sign in itertools.product((-1,1),repeat=3):
  m=tuple(tuple(sign[i] if j==perm[i] else 0 for j in range(3))for i in range(3))
  if det(m)==1:G.add(m)
assert len(G)==24 and I in G
for a,b in itertools.product(G,repeat=2):assert mul(a,b) in G
for a in G:assert mul(a,tuple(zip(*a)))==I
assert any(mul(a,b)!=mul(b,a) for a,b in itertools.product(G,repeat=2))
# Actual leaf payload, exactly lifted from binary32 onto common lattice.
v=decode((SOURCE/"leaf.tsgo").read_bytes())[0][:15]
points=[tuple(lattice(x) for x in p) for p in v]
for a in G:
 t=(1<<148,1<<147,-(1<<148))
 assert witness(points,[add(tuple(dot(row,p) for row in a),t) for p in points])
print("Proper octahedral subgroup: 24 matrices; 576 closure cases; 24 inverses; 24 exact source leaf orbit witnesses.")
