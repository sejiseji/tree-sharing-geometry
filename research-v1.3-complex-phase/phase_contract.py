"""Independent complex and exact-rational phase contract checks.
The time/phase window is a measured numerical policy, not a universal libm rounding theorem."""
from fractions import Fraction as F
from pathlib import Path
import csv,math,cmath,random,json,sys
from dataclasses import dataclass
FREQ=(2.12,2.12*.81)
TMAX=86400.; PMAX=4096.
@dataclass(frozen=True)
class Bank:
 version:int
 phases:tuple
 values:tuple
def create(version,phases):
 p=tuple(phases)
 if not all(k in (0,1) and math.isfinite(x) and abs(x)<=PMAX for k,x in p):return None
 return Bank(version,p,tuple(cmath.exp(1j*x) for k,x in p))
def select(bank,version,phases,t):
 p=tuple(phases)
 if not math.isfinite(t) or not all(math.isfinite(x) and k in (0,1) for k,x in p):
  return 'invalid',None
 if bank is None or bank.version!=version or bank.phases!=p or abs(t)>TMAX:
  a=[FREQ[k]*t+x for k,x in p]
  if not all(map(math.isfinite,a)):return 'invalid',None
  return 'direct',[math.sin(v) for v in a]
 u=tuple(cmath.exp(1j*f*t) for f in FREQ)
 return 'shared',[(u[k]*v).imag for (k,_),v in zip(p,bank.values)]
rng=random.Random(6041)
def unit(a,b):
 d=a*a+b*b;return F(a*a-b*b,d),F(2*a*b,d)
def mul(a,b):return a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]
def rot(a,p):return p[0],*mul(a,p[1:])
for _ in range(10000):
 a=unit(rng.randint(1,50),rng.randint(1,50));b=unit(rng.randint(1,50),rng.randint(1,50))
 p=tuple(F(rng.randint(-1000,1000),rng.randint(1,50)) for i in range(3))
 q=rot(a,p)
 assert sum(x*x for x in q)==sum(x*x for x in p)
 assert rot(mul(a,b),p)==rot(a,rot(b,p))
 assert rot((a[0],-a[1]),q)==p
# The order of rotations around different axes matters.
rx=lambda p:(p[0],-p[2],p[1])
ry=lambda p:(p[2],p[1],-p[0])
assert rx(ry((1,0,0)))!=ry(rx((1,0,0)))
rows=list(csv.DictReader(open(sys.argv[1],newline='')));assert len(rows)==268
phases=[]
for i in range(16):
 for r in rows:
  phi=(float(r['x'])+(i%4)*5.5)*.61+(-float(r['y'])+(i//4)*5.5)*.49
  phases.extend([(0,phi),(1,phi*.81+1.2)])
bank=create(7,phases);assert bank
maxerr=0.;n=0
for t in [0.,1.,86400.,-86400.]+[rng.uniform(-86400,86400) for _ in range(100)]:
 way,val=select(bank,7,phases,t);assert way=='shared'
 direct=[math.sin(FREQ[k]*t+x) for k,x in phases]
 e=max(abs(a-b) for a,b in zip(val,direct));maxerr=max(maxerr,e);n+=len(val)
 assert e<1e-9
assert select(bank,8,phases,1.)[0]=='direct'
shift=phases.copy();shift[0]=(0,shift[0][1]+1.)
assert select(bank,7,shift,1.)[0]=='direct'
assert select(bank,7,phases,86400.01)[0]=='direct'
assert select(bank,7,phases,float('nan'))[0]=='invalid'
assert create(7,[(0,4097.)]) is None
assert select(bank,7,phases,1e308)[0]=='invalid'
result={'rational_rotations':10000,'independent_phase_comparisons':n,'max_in_window_error':maxerr,'time_window_seconds':TMAX,'phase_window_radians':PMAX,'fallback_checks':6,'different_axis_counterexample':True}
Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n')
print(result)
