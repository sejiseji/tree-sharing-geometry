"""Continuous-view numerical audit independent of Godot's interval envelope.
Random interior and boundary points, poses, exact rational projection intervals."""
import math, random, json, itertools
from fractions import Fraction as Q
from pathlib import Path
r=random.Random(20261230);root=Path(__file__).resolve().parent/'results'
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def add(a,b):return [x+y for x,y in zip(a,b)]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def scale(a,t):return [x*t for x in a]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def unit(a):return scale(a,1/norm(a))
def random_dir():return unit([r.gauss(0,1) for _ in range(3)])
def rot(v,k,t):return add(add(scale(v,math.cos(t)),scale(cross(k,v),math.sin(t))),scale(k,dot(k,v)*(1-math.cos(t))))
# Exact fraction scalar check: positive denominator, signed numerator and positive focal interval.
for i in range(40000):
 a,b=sorted([r.randint(-10**6,10**6) for _ in range(2)])
 c,d=sorted([r.randint(1,10**6) for _ in range(2)])
 f0,f1=sorted([r.randint(1,4000) for _ in range(2)])
 x=r.randint(a,b);z=r.randint(c,d);f=r.randint(f0,f1)
 vals=[Q(n*sf,dep) for n in (a,b) for dep in (c,d) for sf in (f0,f1)]
 val=Q(x*f,z)
 assert min(vals)<=val<=max(vals)
report={'scalar_exact_cases':40000,'species':{}}
total=hits=0
for sp in ('camphor','cedar','pine','ginkgo'):
 md=json.load(open(root/f'bounds-{sp}.json'))
 a=json.load(open(root/sp/'runtime.json'));W=a['width'];H=a['height'];T=a['tile'];DP=a['pos_radius'];DA=a['rot_radius'];DF=a['fov_radius']
 keys={}
 for row in a['rows']:
  if row['level']>0:keys.setdefault((row['cell'],row['level']),row)
 count=vis=boundary=0;max_motion=0.
 for row in keys.values():
  g=md['levels'][row['level']-1];anchor=row['anchor']
  C0=anchor['origin'];B0=[anchor[k] for k in ('x','y','z')]
  cells=set()
  for x,y,X,Y in row['rects']:cells.update((i,j) for j in range(y,Y) for i in range(x,X))
  for i in range(3500):
   # Bias half to cell boundary; rotate about arbitrary world direction.
   edge=i%2==0
   t=DA if edge else DA*r.random()
   d=DP if edge else DP*r.random()
   fov=row['anchor_fov']+(DF*(1 if i%4==0 else -1) if edge else DF*r.uniform(-1,1))
   C=add(C0,scale(random_dir(),d));k=random_dir();B=[rot(x,k,t) for x in B0]
   box=r.choice(g)
   p=[box[r.randrange(2)][j] if i%3==0 else r.uniform(box[0][j],box[1][j]) for j in range(3)]
   q=[dot(sub(p,C),b) for b in B]
   q0=[dot(sub(p,C0),b) for b in B0]
   # Validate claimed chord inequality (with engineering guard for input basis rounding).
   actual=norm(sub(q,q0))
   bound=d+2*math.sin(t/2)*norm(sub(p,C0))+.002
   assert actual<=bound,(sp,i,actual,bound)
   max_motion=max(max_motion,actual/max(bound,1e-15))
   z=-q[2];assert z>.1
   f=H/(2*math.tan(math.radians(fov)/2))
   x=W/2+q[0]*f/z;y=H/2-q[1]*f/z
   if 0<=x<W and 0<=y<H:
    vis+=1
    assert (math.floor(x/T),math.floor(y/T)) in cells,(sp,i,row['cell'],x,y)
   count+=1;boundary+=edge
 total+=count;hits+=vis
 report['species'][sp]={'admitted_cells':len(keys),'random_pose_point_pairs':count,'on_cell_boundary':boundary,'onscreen_pairs':vis,'max_motion_to_analytic_upper_bound':max_motion}
# Counterexamples: per-point parallax bound vs pixel error, and near-plane clipping.
# A single changed pixel uses just one pixel of screen budget but can destroy all of
# a tiny leaf's silhouette; no relative IoU or perceptual error follows.
assert 1/518400<.003 and 0/1==0
report.update({'pose_point_pairs':total,'onscreen_pairs':hits,'negative':'single changed pixel of 720x720 falls inside global .3% budget but can delete the entire one-pixel leaf (IoU 0)'})
(root/'numeric.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
