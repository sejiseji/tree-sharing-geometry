"""Independent replay of exported stage and token records without importing the simulator."""
import json,math,hashlib
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
P=Path(__file__).resolve().parent;R=P/'results';S=json.loads((R/'summary.json').read_text());C=json.loads((R/'extended-catalog.json').read_text());spec=json.loads((P.parent/'tsg-individual-environment/specimens.json').read_text());patch=json.loads((P/'prune/integration.json').read_text())
N=S['base_organs'];cut=S['cut'];idx={(x['tree'],x['role'],x['local']):x['id'] for x in C};gone={idx[1,'wood',i] for i in patch['removed_wood']}|{idx[1,'leaf',i] for i in patch['removed_leaves']}
def cell(p):return tuple(math.floor(x)for x in p)
cells=[[cell(p)for p in o['centers']]for o in C]
role=lambda o: 0 if o['role']=='root' or o['level']==5 else 1 if o['role']=='wood' and o['level']==0 else 2
which=[role(o)for o in C];trees=[o['tree']for o in C];stems=[next(i for i,o in enumerate(C) if o['tree']==j and o['parent']==-1)for j in range(3)]
def supply(c):
 x,y,z=c;return max(20,round(75+28*math.sin(x*.53+y*.31)+17*math.cos(y*.69-z*.5)))
def isdry(c,t,stress):
 x,y,z=c;return stress and x in range(-3,3) and y in range(-3,4) and (t in range(24,100) or t in range(cut+4,cut+52))
def lightbudget(xy,t,stress):return 200 if stress and cut+8<=t<cut+32 and -2<=xy[0]<=1 and -2<=xy[1]<=2 else 1000
# independent rational form, subtract all demand from remaining supply (clamp at zero)
def shares(cap,requests):
 demand=sum(requests);ratio=min(Fraction(1),Fraction(cap,demand)) if demand else Fraction(1)
 return [ratio*d for d in requests],max(0,cap-demand)
def verify(label):
 stress=label=='stress';payload=json.loads((R/(label+'.json')).read_text());e=[0]*len(C);rad=[0]*3
 for i in stems:e[i]=2
 active=set(range(N));wait={};stores=[[[0,18],[8,48],[18,96]]for _ in range(3)];flight=[[[0,0]for _ in range(3)]for _ in range(3)]
 spent=0;maxw=0;post=0;no_early=0
 for t,row in enumerate(payload['trace']):
  if t==cut:
   assert all(e[i]==C[i]['n']for i in active)
   for i in gone:e[i]=0;wait.pop(i,None)
   active.difference_update(gone);active.update(range(N,len(C)))
  lo=defaultdict(lambda:[0]*3);so=defaultdict(lambda:[0]*3);nroot=[0]*3
  for i,o in enumerate(C):
   if i not in active:continue
   if o['role']=='leaf' and e[i]>0:lo[cells[i][e[i]-1]][o['tree']]+=e[i]
   if o['role']=='root' and e[i]>=2:so[cells[i][e[i]-1]][o['tree']]+=4;nroot[o['tree']]+=1
  for j,s in enumerate(spec):
   if nroot[j]<3:so[cell([s['origin'][0],s['origin'][1],-.25])][j]+=12
  cols=defaultdict(dict)
  for (x,y,z),d in lo.items():cols[x,y][z]=d
  light=[Fraction(0)]*3;soil=[Fraction(0)]*3
  for xy,col in cols.items():
   budget=lightbudget(xy,t,stress)
   for z in sorted(col,reverse=True):
    grant,budget=shares(budget,col[z])
    light=[x+y for x,y in zip(light,grant)]
  for c,v in so.items():
   grant,_=shares(0 if isdry(c,t,stress) else supply(c),v);soil=[x+y for x,y in zip(soil,grant)]
  assert row['soil_alloc']==[[x.numerator,x.denominator]for x in soil] and row['light_alloc']==[[x.numerator,x.denominator]for x in light]
  water=[min(18,math.floor(q/8))for q in soil];photo_cap=[min(5,math.floor(q/100))for q in light]
  assert water==row['water'] and photo_cap==row['photo_limit']
  # Arrival and growth cannot access any resource sent during this tick.
  pre=[[[a+b for a,b in zip(stores[j][r],flight[j][r])]for r in range(3)]for j in range(3)]
  q={};paid=[];photos=[];spill=[];old=[]
  for j in range(3):
   old.append([sum(stores[j][r][k]+flight[j][r][k]for r in range(3))for k in range(2)])
   s=pre[j];s[0][0]+=water[j];overflow=sum(max(0,p[0]-c)for p,c in zip(s,(32,24,24)));spill.append(overflow)
   for r,c in enumerate((32,24,24)):s[r][0]=min(s[r][0],c)
   a=min(photo_cap[j],s[2][0]);photos.append(a);s[2][0]-=a;s[2][1]+=2*a
   b=int(rad[j]<60 and e[stems[j]]==C[stems[j]]['n'] and min(s[1])>0);paid.append(b);s[1]=[v-b for v in s[1]]
   q[j,0]=128*min(s[0][1],3);q[j,1]=128*min(s[1][0],s[1][1],1);q[j,2]=128*min(s[2][0],s[2][1],3)
  assert old==row['old'] and paid==row['radial_paid'] and photos==row['photo'] and spill==row['spill']
  ready=[i for i in sorted(active) if e[i]<C[i]['n'] and (C[i]['parent']<0 or C[i]['parent'] in active and e[C[i]['parent']]>=max(2,C[i]['slot']+1))]
  wait={i:wait.get(i,t) for i in ready};count=defaultdict(int);by=[[0]*3 for _ in range(3)];selected=[]
  for i in sorted(ready,key=lambda i:(wait[i],i)):
   x,y,z=cells[i][e[i]];r=which[i];j=trees[i];k=(r==0,x,y,z)
   if r==0:lim=0 if isdry((x,y,z),t,stress) else max(2,supply((x,y,z))//12)
   else:lim=8+max(0,lightbudget((x,y),t,stress)-sum(sum(v) for h,v in cols.get((x,y),{}).items() if h>z))//50
   if count[k]<lim and by[j][r]<q[j,r]:
    selected.append(i);count[k]+=1;by[j][r]+=1
  selected.sort();assert selected==row['grants'] and by==row['by_tree_role']
  assert not (set(selected)&gone) if t>=cut else not any(i>=N for i in selected)
  if t>=cut:post+=sum(i>=N for i in selected)
  for j,s in enumerate(pre):
   tok=[math.ceil(n/128)for n in by[j]]
   debit=[[0,tok[0]],[tok[1],tok[1]],[tok[2],tok[2]]]
   for r in range(3):s[r]=[x-y for x,y in zip(s[r],debit[r])]
   rw=min(s[0][0],18);tw=min(s[1][0],18)
   reserve=min(64,max(0,C[stems[j]]['n']-e[stems[j]]-by[j][1])+max(0,60-rad[j]-paid[j]))
   tc=min(18,max(0,s[1][1]-reserve));cc=min(18,max(0,s[2][1]-32)) if photos[j] else 0
   assert [rw,tw,tc,cc]==row['sent'][j]
   s[0][0]-=rw;s[1][0]-=tw;s[1][1]-=tc;s[2][1]-=cc
   flight[j]=[[0,tc],[rw,cc],[tw,0]];stores[j]=s
   consumed=[spill[j]+photos[j]+paid[j]+tok[1]+tok[2],paid[j]+sum(tok)]
   assert consumed==row['used'][j] and all(v>=0 for r in stores[j]+flight[j]for v in r)
   end=[sum(stores[j][r][k]+flight[j][r][k]for r in range(3))for k in range(2)]
   assert end==row['after'][j] and [old[j][0]+water[j],old[j][1]+2*photos[j]]==[end[k]+consumed[k]for k in range(2)]
   assert stores[j]==row['stores'][j] and flight[j]==row['flights'][j]
   rad[j]+=paid[j];maxw=max(maxw,*[x[0]for x in stores[j]])
   if not any(o['tree']==j and o['role']=='leaf' and e[i]>0 for i,o in enumerate(C)):assert photos[j]==0;no_early+=1
  for i in selected:e[i]+=1;wait[i]=t+1
  assert hashlib.sha256(bytes(e)+bytes(rad)).hexdigest()==row['digest'] and rad==row['radial']
  spent+=len(selected)
 assert all(e[i]==(0 if i in gone else C[i]['n'])for i in range(len(C)))
 return {'ticks':len(payload['trace']),'ordered_grants':spent,'new_grants':post,'no_leaf_photo_zero_rows':no_early,'max_retained_water':maxw,'resource_balances_checked':len(payload['trace'])*6}
out={name:verify(name) for name in ('normal','stress')};(R/'independent.json').write_text(json.dumps(out,indent=2));print(out)
