import random,math,json,sys
from pathlib import Path
from selector import bound,select,NEAR,MID,FAR
rng=random.Random(137)
def draw_sphere(r):
 a=[rng.gauss(0,1) for _ in range(3)];s=r*rng.random()**(1/3)/math.sqrt(sum(v*v for v in a));return [v*s for v in a]
ratio=0
for _ in range(120000):
 r=rng.uniform(.002,3);z=r+rng.uniform(.101,150);c=(rng.uniform(-80,80),rng.uniform(-50,50),z);f=rng.uniform(60,6000)
 a=[x+y for x,y in zip(c,draw_sphere(r))];b=[x+y for x,y in zip(c,draw_sphere(r))]
 d=math.dist(a,b);u=bound(c,r,d,f,.1)
 actual=f*max(abs(a[i]/a[2]-b[i]/b[2]) for i in (0,1))
 assert actual<=u+1e-10
 ratio=max(ratio,actual/u)
# Analytic Lipschitz upper bound for common wind deformation, at fixed uniform detail/time.
g=2/9.6;w=math.hypot(.27,.19);d=math.sqrt(.87**2+1.65**2+.62**2)
l=.18*(g+w)+.065*(g+.71*w)+.022*(g+d)+.012*(g+d)
extent=.18+.065+.022+.012
assert l<.25 and extent<.30
def wind(p,t,detail):
 x,y,z=p;h=max(0,min(1,y/9.6))**2;b=t*1.35+x*.27+z*.19;d=t*3.2+y*1.65+x*.87+z*.62
 return x+h*(.18*math.sin(b)+detail*.022*math.sin(d)),y,z+h*(.065*math.sin(b*.71+.7)+detail*.012*math.sin(d+1.2))
actual_l=0
for _ in range(40000):
 p=[rng.uniform(-10,15) for _ in range(3)];q=[x+rng.uniform(-1,1) for x in p];t=rng.uniform(0,100);a=rng.random()
 wp=wind(p,t,a);wq=wind(q,t,a)
 assert math.dist(p,wp)<=.30
 assert math.dist(wp,wq)<=1.25*math.dist(p,q)+1e-10
 actual_l=max(actual_l,math.dist(wp,wq)/math.dist(p,q))
# Runtime capture of continuing wind phase; no reset of time when changing mesh.
report=json.load(open('results-v2/godot-wind-certified/godot-metrics.json'))
times=[a['wind_time'] for a in report['transitions']]
assert all(a<b for a,b in zip(times,times[1:]))
assert [x['level'] for x in report['transitions']]==[0,1,2,0,0]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tsg-canopy-foundation'))
from pixels import compare
v=compare('results-v2/godot-wind-certified/near_phase_a.png','results-v2/godot-wind-certified/near_phase_b.png')
assert v['pixels']>0
print(json.dumps({'projection_cases':120000,'max_measured_to_upper_bound':ratio,'wind_cases':40000,'wind_extent_bound_m':extent,'wind_displacement_lipschitz_upper_bound':l,'max_measured_wind_distance_ratio':actual_l,'phase_image_diff':v,'phase_times':times},indent=2))
