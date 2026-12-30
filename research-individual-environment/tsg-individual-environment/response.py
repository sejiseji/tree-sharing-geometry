"""Procedural visual response from the finite prior environmental snapshot.
No claim of biological growth, biomechanics, or collisions being universally eliminated."""
import json,math
from pathlib import Path
from nes import cell,soil_supply,LIGHT
class Field:
 def __init__(self,path,i,origin):
  self.data=json.loads(Path(path).read_text());self.i=i;self.origin=origin
  self.L={(x,y,z):(incoming,out,g) for x,y,z,incoming,out,g in self.data['light']}
  self.S={(x,y,z):(s,out,g) for x,y,z,s,out,g in self.data['soil']}
  self.profile=self.data['profiles'][str(i)]
  self.others=[v for v in self.data['specimens'] if v['id']!=i]
 def world(self,p):return tuple(a+b for a,b in zip(p,self.origin))
 def other_pressure(self,p):
  x,y,z=cell(self.world(p));d=0.
  for i in (-1,0,1):
   for j in (-1,0,1):
    for k in (-1,0,1):
     c=(x+i,y+j,z+k)
     row=self.L.get(c)
     if row:d+=sum(g[1] for g in row[2] if g[0]!=self.i)/(1+abs(i)+abs(j)+abs(k))
  return min(1,d/550.)
 def light(self,p):
  x,y,z=cell(self.world(p))
  # Neighbor-consumed budget above, not own self-shade.
  other=0.
  for (a,b,h),(_,_,g) in self.L.items():
   if (a,b)==(x,y) and h>z:other+=sum(n/d for i,_,n,d in g if i!=self.i)
  return max(0,1-other/LIGHT)
 def water(self,p):
  c=cell(self.world(p));row=self.S.get(c);s=soil_supply(c)
  other=sum(g[1] for g in row[2] if g[0]!=self.i) if row else 0
  # Higher residual supply per competing demand, abstract preference signal.
  return min(1,s/110.)*(1/(1+other/max(1,s)))
 def away(self):
  x,y,_=self.origin;ax=ay=0.
  for t in self.others:
   a,b,_=t['origin'];dx=x-a;dy=y-b;d=math.hypot(dx,dy)
   if 0<d<9:
    w=(9-d)/9;ax+=w*dx/d;ay+=w*dy/d
  n=math.hypot(ax,ay)
  return (ax/max(1,n),ay/max(1,n))
 def steer_root(self,start,az,length,depth):
  def q(a):
   p=(start[0]+length*math.cos(a),start[1]+length*math.sin(a),depth)
   return self.water(p)
  options=[az,az-.27,az+.27]
  best=max(options,key=lambda a:q(a)-(.035 if a!=az else 0))
  score=q(best)
  return best,length*(.82+.21*score)
