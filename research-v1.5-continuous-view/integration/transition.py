"""Audit when a continuous leaf translation is allowed without changing shape.
End-point candidates alone do not imply a legal interpolation on a nonconvex attachment guide."""
from pathlib import Path
import math,json,sys,collections,random
src=Path(sys.argv[1]);out=Path(sys.argv[2]);eps=1e-6
summary={}
for species in ['camphor','pine','ginkgo','cedar']:
 md=json.loads((src/species/'model.json').read_text())
 base={str(x['id']):x for x in md['base']};auth={str(x['id']):x for x in md['authored']}
 assert set(base)==set(auth);records=[];groups=collections.defaultdict(list)
 for k,a in base.items():
  b=auth[k];assert a['group']==b['group']
  if a['tip']:assert a['verts']==b['verts']
  p,q=a['verts'],b['verts'];assert len(p)==len(q)>0
  d=[q[0][j]-p[0][j] for j in range(3)]
  worst=max(abs((y[j]-x[j])-d[j]) for x,y in zip(p,q) for j in range(3))
  # Per-vertex displacement residual from a common translation, not a rigid-rotation certificate.
  kind='unchanged' if p==q else ('translation' if worst<=eps else 'other')
  groups[str(a['group'])].append(kind)
  records.append({'id':k,'group':str(a['group']),'kind':kind,'translation_residual':worst,'movement':math.sqrt(sum(x*x for x in d))})
 counts=collections.Counter(x['kind'] for x in records)
 safe=sum(all(x!='other' for x in vals) for vals in groups.values())
 summary[species]={'records':len(records),'groups':len(groups),'type':dict(counts),'translation_or_unchanged_groups':safe,'max_residual':max(x['translation_residual'] for x in records)}
 (out/f'{species}-transition.json').write_text(json.dumps(records,separators=(',',':')))
 print(species,summary[species],flush=True)
# Exact rational interpolation proof by arithmetic checks; local convex boxes, not arbitrary branch-guide attachment.
from fractions import Fraction as F
rng=random.Random(89217)
for _ in range(5000):
 p=tuple(F(rng.randrange(-30,31),7) for _ in range(3));q=tuple(F(rng.randrange(-30,31),7) for _ in range(3))
 d=tuple(F(rng.randrange(-3,4),9) for _ in range(3));t=F(rng.randrange(0,101),100)
 P=tuple(x+t*y for x,y in zip(p,d));Q=tuple(x+t*y for x,y in zip(q,d))
 assert tuple(x-y for x,y in zip(P,Q))==tuple(x-y for x,y in zip(p,q))
 assert all(min(x,x+y)<=z<=max(x,x+y) for x,y,z in zip(p,d,P))
# Guide endpoint counterexample, both points valid but segment invalid.
allowed=lambda p: p[0]**2+p[1]**2>=F(1,4)
a=(F(-1),F(0));b=(F(1),F(0));mid=tuple((x+y)/2 for x,y in zip(a,b))
assert allowed(a) and allowed(b) and not allowed(mid)
summary['rational_translation_checks']=5000;summary['nonconvex_guide_counterexample']=True
(out/'transition-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
