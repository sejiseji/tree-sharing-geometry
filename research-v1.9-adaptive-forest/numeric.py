"""Independent exact rational tests of the fast camera-axis envelope.
Integer matrices are not assumed orthonormal here: the row-L1 extent algebra
works for any linear matrix; a separate Euclidean radius argument assumes a rotation.
"""
from fractions import Fraction as F
from random import Random
import itertools,json
from pathlib import Path
rng=Random(917319);cases=25000;corners=0;sampled=0
def transform(m,x):return tuple(sum(a*b for a,b in zip(r,x))for r in m)
for _ in range(cases):
 center=[F(rng.randrange(-1000,1001),rng.randrange(1,20))for j in range(3)]
 half=[F(rng.randrange(0,50),rng.randrange(1,20))for j in range(3)]
 m=[[F(rng.randrange(-30,31),rng.randrange(1,20))for j in range(3)]for i in range(3)]
 q=transform(m,center);r=transform([[abs(a)for a in row]for row in m],half)
 for sig in itertools.product((-1,1),repeat=3):
  pt=transform(m,[c+s*h for c,s,h in zip(center,sig,half)])
  assert all(c-h<=x<=c+h for c,h,x in zip(q,r,pt));corners+=1
 pt=transform(m,[c+F(rng.randrange(-100,101),100)*h for c,h in zip(center,half)])
 assert all(c-h<=x<=c+h for c,h,x in zip(q,r,pt));sampled+=1
 # Perspective interval with a positive denominator and positive scale.
 a,b=sorted((F(rng.randrange(-100,100),7),F(rng.randrange(-100,100),7)))
 z0,z1=sorted((F(rng.randrange(1,100),11),F(rng.randrange(1,100),11)))
 f0,f1=sorted((F(rng.randrange(1,120),9),F(rng.randrange(1,120),9)))
 vals=[x/z*f for x in (a,b)for z in (z0,z1)for f in (f0,f1)]
 weights=[F(rng.randrange(101),100)for j in range(3)]
 v=(a+weights[0]*(b-a))/(z0+weights[1]*(z1-z0))*(f0+weights[2]*(f1-f0))
 assert min(vals)<=v<=max(vals)
res=dict(cases=cases,corner_checks=corners,interior_checks=sampled,perspective_checks=cases,seed=917319)
print(res);(Path(__file__).parent/'final'/'numeric.json').write_text(json.dumps(res,indent=2))
