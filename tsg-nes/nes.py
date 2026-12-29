"""Finite Neighborhood Environment Contract (NES).
Abstract integer demands/supplies, exact rational allocation, synchronous fields.
Not photosynthesis, fluid flow or a biological growth model."""
from fractions import Fraction as Q
from collections import defaultdict
from math import sin,cos,floor
LIGHT=1000
def soil_supply(cell):
 x,y,z=cell
 return max(20,round(75+28*sin(x*.53+y*.31)+17*cos(y*.69-z*.5)))
def allocate(supply,demands):
 if type(supply)!=int or supply<0 or any(type(v)!=int or v<0 for v in demands.values()):raise ValueError("invalid supply/demand")
 total=sum(demands.values());use=min(supply,total)
 out={i:Q(d*use,total) if total else Q(0) for i,d in sorted(demands.items())}
 assert sum(out.values())+supply-use==supply
 return out,supply-use
def column_light(column):
 remaining=LIGHT;out={}
 for z,demands in sorted(column.items(),reverse=True):
  grants,rem=allocate(remaining,demands)
  out[z]=(remaining,grants,rem);remaining=rem
 return out,remaining
def group_columns(leaf):
 out=defaultdict(dict)
 for (x,y,z),d in leaf.items():
  if d:out[x,y][z]=d
 return dict(out)
def direct(leaf,roots):
 cols={p:column_light(a) for p,a in group_columns(leaf).items()}
 soil={c:allocate(soil_supply(c),d) for c,d in roots.items() if d}
 return cols,soil
def incremental(old_leaf,old_roots,new_leaf,new_roots,previous):
 before=group_columns(old_leaf);after=group_columns(new_leaf)
 old_cols,old_soil=previous;cols={};soil={}
 ncol=0;nsoil=0
 for col,items in after.items():
  if before.get(col)==items:cols[col]=old_cols[col]
  else:cols[col]=column_light(items);ncol+=1
 for c,demands in new_roots.items():
  if not demands:continue
  if old_roots.get(c)==demands:soil[c]=old_soil[c]
  else:soil[c]=allocate(soil_supply(c),demands);nsoil+=1
 return (cols,soil),ncol,nsoil
def cell(p):return tuple(floor(c) for c in p)
def accumulate(points,weight=1):
 d=defaultdict(lambda:defaultdict(int))
 for i,ps in points.items():
  for p in ps:d[cell(p)][i]+=weight
 return {k:dict(v) for k,v in d.items()}
def make_json(leaf,roots):
 field=direct(leaf,roots);L,S=field
 def serq(q):return [q.numerator,q.denominator]
 # share cells, each tree's grant and its own demand remains explicit
 lights=[]
 for (x,y),(col,rem) in sorted(L.items()):
  for z,(incoming,grants,out) in sorted(col.items()):
   c=x,y,z;lights.append([*c,incoming,out,[[i,leaf[c][i],*serq(q)] for i,q in grants.items()]])
 soil=[]
 for c,(grants,rem) in sorted(S.items()):
  soil.append([*c,soil_supply(c),rem,[[i,roots[c][i],*serq(q)] for i,q in grants.items()]])
 return {'light_budget':LIGHT,'light':lights,'soil':soil}
