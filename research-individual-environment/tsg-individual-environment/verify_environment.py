import json,collections
from fractions import Fraction
from pathlib import Path
from nes import direct,incremental
def extract(path):
 d=json.loads(path.read_text());L={tuple(r[:3]):{a[0]:a[1] for a in r[5]} for r in d['light']};S={tuple(r[:3]):{a[0]:a[1] for a in r[5]} for r in d['soil']}
 # Independent exact rational arithmetic directly over serialized demands.
 by=collections.defaultdict(list)
 for r in d['light']:by[tuple(r[:2])].append(r)
 for xy,col in by.items():
  available=d['light_budget']
  for x,y,z,incoming,out,g in sorted(col,key=lambda r:-r[2]):
   assert available==incoming;demand=sum(a[1] for a in g);used=min(available,demand)
   assert out==available-used
   assert all(Fraction(n,q)==Fraction(w*used,demand) for i,w,n,q in g)
   available=out
 for x,y,z,supply,out,g in d['soil']:
  demand=sum(a[1] for a in g);used=min(supply,demand)
  assert out==supply-used
  assert all(Fraction(n,q)==Fraction(w*used,demand) for i,w,n,q in g)
 return L,S
base=Path(__file__).resolve().parent/'results'
a,b=extract(base/'field.json');c,d=extract(base/'field-responsive.json')
old=direct(a,b);new=direct(c,d);inc,nc,ns=incremental(a,b,c,d,old);assert inc==new
report={'exact_rational_serialized_checks':True,'incremental_matches_direct':True,'changed_light_columns':nc,'total_light_columns':len(new[0]),'changed_soil_cells':ns,'total_soil_cells':len(new[1])}
(base/'environment-verification.json').write_text(json.dumps(report,indent=2));print(report)
