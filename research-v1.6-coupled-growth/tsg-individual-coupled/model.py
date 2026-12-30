"""Finite root/crown feedback + resource-constrained growth / pruning. No physiological calibration."""
from pathlib import Path
import json,math,collections,hashlib,time,sys
from fractions import Fraction as F
D=Path(__file__).resolve().parent;BASE=D.parent
C=json.loads((BASE/'tsg-individual-growth/results/catalog.json').read_text());BASE_N=len(C)
patch=json.loads((D/'prune/integration.json').read_text())
specs=json.loads((BASE/'tsg-individual-environment/specimens.json').read_text())
origin=specs[1]['origin']
lookup={(o['tree'],o['role'],o['local']):o['id'] for o in C}
removed={lookup[1,'wood',i] for i in patch['removed_wood']}|{lookup[1,'leaf',i] for i in patch['removed_leaves']}
def avg(v):return tuple(math.fsum(p[k] for p in v)/len(v) for k in range(3))
def world(p):return tuple(a+b for a,b in zip(p,origin))
for r in patch['new_wood']:
 lev,first,n,k=r['geometry'];v=r['vertices'];i=len(C);lookup[1,'wood',r['id']]=i
 C.append(dict(id=i,tree=1,role='wood',local=r['id'],parent=lookup[1,'wood',r['parent']],slot=r['socket'],level=lev,n=n,centers=[world(avg(v[j*k:(j+1)*k])) for j in range(n)],new=True))
for r in patch['new_leaves']:
 v=r['vertices'];i=len(C);lookup[1,'leaf',r['id']]=i;pet=avg(v[:2]);tip=avg(v)
 C.append(dict(id=i,tree=1,role='leaf',local=r['id'],parent=lookup[1,'wood',r['parent']],slot=r['socket'],level=6,n=4,centers=[world(tuple(a+(b-a)*k/4 for a,b in zip(pet,tip))) for k in (1,2,3,4)],new=True))
N=len(C);stages=[o['n'] for o in C];tree=[o['tree'] for o in C]
role=[0 if o['role']=='root' or o['level']==5 else 1 if o['role']=='wood' and o['level']==0 else 2 for o in C]
children=collections.defaultdict(list)
for o in C:
 if o['parent']>=0:children[o['parent']].append(o['id'])
def cell(p):return tuple(math.floor(a) for a in p)
cells=[[cell(p) for p in o['centers']] for o in C]
collar=[cell((s['origin'][0],s['origin'][1],-.25))for s in specs]
leafids=[o['id'] for o in C if o['role']=='leaf'];rootids=[o['id'] for o in C if o['role']=='root']
K=128; RAD=60
seed_w=[0,8,18];seed_c=[18,48,96] # explicit external initial reserves per tree
def soil(c):
 x,y,z=c;return max(20,round(75+28*math.sin(x*.53+y*.31)+17*math.cos(y*.69-z*.5)))
def dry(c,t,stress,cut):
 x,y,z=c
 return stress and -3<=x<=2 and -3<=y<=3 and ((24<=t<100) or (cut is not None and cut+4<=t<cut+52))
def shade(xy,t,stress,cut):return stress and cut is not None and cut+8<=t<cut+32 and -2<=xy[0]<=1 and -2<=xy[1]<=2
def allocate(s,requests):
 total=sum(requests);used=min(total,s)
 q=tuple(F(d*used,total) if total else F(0) for d in requests)
 assert sum(q)+s-used==s
 return q,s-used
def field(e,t,stress,cut,cache=None):
 L={};S={};nr=[0]*3
 def put(d,c,i,n):
  a=d.setdefault(c,[0]*3);a[i]+=n
 for i in rootids:
  if e[i]>=2:put(S,cells[i][e[i]-1],tree[i],4);nr[tree[i]]+=1
 for j in range(3):
  if nr[j]<3:put(S,collar[j],j,12) # explicit nursery uptake until 3 root sites are active
 for i in leafids:
  if e[i]>0:put(L,cells[i][e[i]-1],tree[i],e[i])
 lightcols=collections.defaultdict(list)
 for (x,y,z),r in L.items():lightcols[x,y].append((z,tuple(r)))
 lg=[F(0)]*3;sg=[F(0)]*3;hits=0;miss=0;rc={}
 def memo(key,fn):
  nonlocal hits,miss
  if cache is not None and key in cache:hits+=1;rc[key]=cache[key];return cache[key]
  miss+=1;v=fn();rc[key]=v;return v
 for xy,ls in sorted(lightcols.items()):
  s=200 if shade(xy,t,stress,cut) else 1000
  key=('L',s,tuple(sorted(ls,reverse=True)))
  def calc():
   rem=s;g=[F(0)]*3
   for z,req in key[2]:
    q,rem=allocate(rem,req)
    for j in range(3):g[j]+=q[j]
   return tuple(g)
  for j,q in enumerate(memo(key,calc)):lg[j]+=q
 for c,req in sorted(S.items()):
  s=0 if dry(c,t,stress,cut) else soil(c);key=('S',s,tuple(req))
  for j,q in enumerate(memo(key,lambda:allocate(s,req)[0])):sg[j]+=q
 if cache is not None:cache.clear();cache.update(rc)
 # Each abstract token is an aggregate allowance, not a physical unit. Excess remains external.
 water=[min(18,int(q//8)) for q in sg]
 photo=[min(5,int(q//100)) for q in lg]
 return water,photo,L,hits,miss,[[int(q.numerator),int(q.denominator)] for q in sg],[[int(q.numerator),int(q.denominator)]for q in lg]
def valid(i,e,enabled):
 p=C[i]['parent']
 return i in enabled and e[i]<stages[i] and (p<0 or (p in enabled and e[p]>=max(2,C[i]['slot']+1)))
def digest(e,rad):return hashlib.sha256(bytes(e)+bytes(rad)).hexdigest()
def run(stress,cut=None,fast=False,max_ticks=800,record=True):
 enabled=set(range(BASE_N));e=[0]*N;rad=[0]*3
 for i,o in enumerate(C[:BASE_N]):
  if o['parent']<0:e[i]=2
 # Each role owns its water and carbon; transit separately accounted.
 stores=[[list(x) for x in zip(seed_w,seed_c)]for j in range(3)]
 flights=[[[0,0]for r in range(3)]for j in range(3)]
 wait={i:0 for i in enabled if valid(i,e,enabled)};cache={} if fast else None
 snaps={0:{'e':e[:],'radial':rad[:]}};trace=[];first=None;finished=None;hits=miss=scans=0;start=time.perf_counter()
 for t in range(max_ticks):
  if cut is not None and t==cut:
   assert first is not None and all(e[i]==stages[i] for i in enabled)
   for i in removed:e[i]=0;wait.pop(i,None)
   enabled-=removed;enabled.update(range(BASE_N,N))
   if fast:
    for i in range(BASE_N,N):
     if valid(i,e,enabled):wait[i]=t
   snaps[t]={'e':e[:],'radial':rad[:],'after_cut':True}
  water,photo,L,h,m,soilq,lightq=field(e,t,stress,cut,cache);hits+=h;miss+=m
  lightcol=collections.defaultdict(dict)
  for (x,y,z),r in L.items():lightcol[x,y][z]=sum(r)
  old=tuple(tuple(sum(a[j][r][k]+b[j][r][k] for r in range(3)) for k in range(2)) for j in range(3) for a,b in [(stores,flights)])
  pre=[];quotas={};photos=[];radpay=[];spill=[]
  for j in range(3):
   s=[[stores[j][r][k]+flights[j][r][k]for k in range(2)]for r in range(3)]
   s[0][0]+=water[j];overflow=0
   for r,cap in enumerate((32,24,24)):
    overflow+=max(0,s[r][0]-cap);s[r][0]=min(s[r][0],cap)
   spill.append(overflow);p=min(s[2][0],photo[j]);s[2][0]-=p;s[2][1]+=2*p;photos.append(p)
   # Separate paid radial permit, before prefix grants: no token double use.
   stem=next(i for i,o in enumerate(C[:BASE_N]) if o['tree']==j and o['parent']<0)
   rp=int(rad[j]<RAD and e[stem]==stages[stem] and min(s[1])>=1)
   s[1][0]-=rp;s[1][1]-=rp;radpay.append(rp)
   quotas[j,0]=K*min(3,s[0][1]);quotas[j,1]=K*min(1,*s[1]);quotas[j,2]=K*min(3,*s[2]);pre.append(s)
  if not fast:wait={i:wait.get(i,t) for i in enabled if valid(i,e,enabled)};scans+=len(enabled)
  else:scans+=len(wait)
  assert all(valid(i,e,enabled) for i in wait)
  initial_q=dict(quotas);cap={};grants=[];by=[[0]*3 for _ in range(3)]
  for i in sorted(wait,key=lambda i:(wait[i],i)):
   x,y,z=cells[i][e[i]];r=role[i];j=tree[i];key=(r==0,x,y,z)
   if key not in cap:
    if r==0:cap[key]=0 if dry((x,y,z),t,stress,cut) else max(2,soil((x,y,z))//12)
    else:
     incoming=max(0,(200 if shade((x,y),t,stress,cut) else 1000)-sum(v for h,v in lightcol.get((x,y),{}).items() if h>z))
     cap[key]=8+incoming//50
   if cap[key] and quotas[j,r]:
    cap[key]-=1;quotas[j,r]-=1;grants.append(i);by[j][r]+=1
  used=[];send=[];after=[]
  for j,s in enumerate(pre):
   tokens=[(g+K-1)//K for g in by[j]];assert all(by[j][r]<=initial_q[j,r] for r in range(3))
   assert s[0][1]>=tokens[0] and min(s[1])>=tokens[1] and min(s[2])>=tokens[2]
   s[0][1]-=tokens[0]
   for r in (1,2):
    for k in range(2):s[r][k]-=tokens[r]
   used.append([spill[j]+photos[j]+radpay[j]+tokens[1]+tokens[2],radpay[j]+sum(tokens)])
   # Sends are from the post-debit snapshot only. No same-tick relay.
   rw=min(18,s[0][0]);tw=min(18,s[1][0]);stem=next(i for i,o in enumerate(C[:BASE_N]) if o['tree']==j and o['parent']<0)
   reserve=min(64,max(0,stages[stem]-e[stem]-by[j][1])+max(0,RAD-rad[j]-radpay[j]))
   tc=min(18,max(0,s[1][1]-reserve));cc=min(18,max(0,s[2][1]-32)) if photos[j]>0 else 0
   s[0][0]-=rw;s[1][0]-=tw;s[1][1]-=tc;s[2][1]-=cc
   flights[j]=[[0,tc],[rw,cc],[tw,0]];stores[j]=s
   a=[sum(stores[j][r][k]+flights[j][r][k]for r in range(3))for k in range(2)]
   assert [old[j][0]+water[j],old[j][1]+2*photos[j]]==[a[k]+used[j][k]for k in range(2)]
   after.append(a);send.append([rw,tw,tc,cc]);rad[j]+=radpay[j]
   assert 0<=rad[j]<=RAD and all(x>=0 for pair in stores[j]+flights[j] for x in pair)
  grants.sort()
  for i in grants:
   e[i]+=1
   if e[i]==stages[i]:wait.pop(i)
   else:wait[i]=t+1
  for i in grants:
   for k in children[i]:
    if k not in wait and valid(k,e,enabled):wait[k]=t+1
  if not first and all(e[i]==stages[i] for i in enabled):first=t+1
  mature=all(e[i]==stages[i] for i in enabled)
  if cut is not None and t>=cut and mature and all(q==RAD for q in rad):finished=t+1
  row={'t':t+1,'water':water,'photo_limit':photo,'photo':photos,'spill':spill,'used':used,'sent':send,'stores':stores,'flights':flights,'old':old,'after':after,'radial':rad[:],'radial_paid':radpay,'by_tree_role':by,'grants':grants,'digest':digest(e,rad),'soil_alloc':soilq,'light_alloc':lightq,
       'stages':[[sum(e[i] for i in enabled if tree[i]==j and role[i]==r) for r in range(3)]for j in range(3)],'new_stages':sum(e[BASE_N:])}
  # freeze mutable lists before the next step
  if record:trace.append(json.loads(json.dumps(row)))
  if t+1 in (18,36,52,72,96,120,145,180,200,240,300,400,500,600) or t+1==first or t+1==finished or cut is not None and t+1 in (cut-1,cut+12,cut+30,cut+60,cut+90):snaps[t+1]={'e':e[:],'radial':rad[:]}
  if cut is None and mature and all(q==RAD for q in rad):finished=t+1;break
  if finished:break
 return dict(first=first,finished=finished,trace=trace,snapshots=snaps,stage=e,scans=scans,cache=[hits,miss],elapsed=time.perf_counter()-start)
if __name__=='__main__':
 for stress in (False,True):
  a=run(stress,fast=True,record=False)
  print('pilot',stress,a['first'],a['finished'],a['elapsed'],flush=True)
