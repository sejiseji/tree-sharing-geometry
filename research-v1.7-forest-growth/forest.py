"""TSG v1.7 candidate: finite dynamic organ forest, not a botanical calibration.
Integer coordinates (0.5 m grid); immutable IDs; one tick delayed transport.
"""
from dataclasses import dataclass,asdict
from collections import defaultdict,Counter
from pathlib import Path
import argparse,json,hashlib,time
D=Path(__file__).parent
DIR=((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1))
@dataclass
class Node:
 id:int;tree:int;parent:int;kind:str;pos:tuple;order:int;depth:int;born:int;heading:int;w:int=0;c:int=0
 # kind collar,trunk,branch,root; branch is a foliage-bearing woody organ
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def key(p):return tuple(v//2 for v in p)
def allocate(cap,ids):
 # exact deterministic integer split; stable recipient order, no loss
 n=len(ids)
 return {i:cap//n+(j<cap%n) for j,i in enumerate(sorted(ids))} if n else {}
def soil(p,t,stress):
 x,y,z=p
 return 0 if stress and -2<=x<=2 and -2<=y<=2 and (20<=t<65 or 102<=t<125) else 10+(x*7+y*11+z*3)%7
def sunlight(p,t,stress):
 x,y=p
 return 2 if stress and -2<=x<=2 and -1<=y<=2 and 65<=t<90 else 14
class Forest:
 def __init__(self,stress=False,shared=False,spacing=9,n=12):
  self.stress=stress;self.shared=shared;self.nodes={};self.next=0;self.dead=set();self.flights=[];self.memo={};self.hits=0;self.miss=0;self.events=[];self.births=[];self.snap={};self.ledger=[];self.cuts=[];self.changed=set();self.audit=[];self.counterfactual=Counter();self.wounds=set();self.regrowth=set();self.reservation=Counter()
  self.index=(defaultdict(set),defaultdict(lambda:defaultdict(set)),Counter(),defaultdict(Counter));self.pending=[];self.index_updates=0;self.index_scans=0
  self.specs=[]
  cols=4 if n==12 else __import__('math').ceil(n**.5);rows=(n+cols-1)//cols
  for j in range(n):
   a=((j%cols)*spacing-(cols-1)*spacing//2+(j*17%3-1),(j//cols)*spacing-(rows-1)*spacing//2+(j*13%3-1),0)
   self.specs.append(dict(origin=a,height=12+j*7%9,width=5+j*7%5,root=6+j*3%7,phase=(j*3)%8,interval=2+j%2))
   i=self.spawn(j,-1,'collar',a,0,0,0,0,20,70)
   self.spawn(j,i,'trunk',add(a,(0,0,2)),0,1,0,0,8,24)
   for h in (self.specs[j]['phase'],(self.specs[j]['phase']+4)%8):
    x,y=DIR[h];self.spawn(j,i,'root',add(a,(x,y,-1)),0,1,0,h,4,12)
   # juvenile foliage-bearing lateral pair
   tr=i+1
   for h in ((j+2)%8,(j+6)%8):
    x,y=DIR[h];self.spawn(j,tr,'branch',add(self.nodes[tr].pos,(x,y,1)),1,1,0,h,6,14)
 def spawn(self,j,p,k,pos,o,d,t,h,w=0,c=0):
  i=self.next;self.next+=1;self.nodes[i]=Node(i,j,p,k,pos,o,d,t,h,w,c);self.births.append(i);self.pending.append((1,self.nodes[i]));return i
 def budget(self):
  return [sum(getattr(o,r) for o in self.nodes.values())+sum(v for _,_,k,v in self.flights if k==r) for r in ('w','c')]
 def memoalloc(self,cap,ids):
  ids=sorted(ids);s=(cap,len(ids))
  if self.shared and s in self.memo:q=self.memo[s];self.hits+=1
  else:
   q=tuple(cap//len(ids)+(j<cap%len(ids)) for j in range(len(ids)));self.miss+=1
   if self.shared:self.memo[s]=q
  return dict(zip(ids,q))
 def cut(self,t,j):
  # remove a real branch subtree, not the trunk/root. No old ID reused.
  ch=defaultdict(list)
  for o in self.nodes.values():ch[o.parent].append(o.id)
  candidates=[o for o in self.nodes.values() if o.tree==j and o.kind=='branch' and self.nodes[o.parent].kind=='trunk' and o.depth==1]
  if not candidates:return [0,0]
  def descendants(i):
   q=[i]
   for a in q:q.extend(ch[a])
   return q
  victim=max(candidates,key=lambda o:(len(descendants(o.id)),o.pos[2],-o.id))
  ids=set(descendants(victim.id));loss=[sum(getattr(self.nodes[i],r) for i in ids) for r in ('w','c')]
  retained=[]
  for a,b,k,v in self.flights:
   if a in ids or b in ids:loss[k=='c']+=v
   else:retained.append((a,b,k,v))
  self.flights=retained
  for i in sorted(ids):self.dead.add(i);self.pending.append((-1,self.nodes[i]));del self.nodes[i]
  self.wounds.add(victim.parent);self.reservation[j]+=len(ids);self.regrowth-=ids
  self.cuts.append(dict(t=t,tree=j,root=victim.id,host=victim.parent,removed=sorted(ids),loss=loss))
  return loss
 def field(self,t):
  if self.shared:
   soil_sites,lightcols,crowd,owners=self.index
   for sign,o in self.pending:
    a=key(o.pos);crowd[a]+=sign;owners[a][o.tree]+=sign
    if crowd[a]==0:del crowd[a]
    if owners[a][o.tree]==0:del owners[a][o.tree]
    if not owners[a]:del owners[a]
    if o.kind=='root':
     if sign>0:soil_sites[a].add(o.id)
     else:
      soil_sites[a].remove(o.id)
      if not soil_sites[a]:del soil_sites[a]
    if o.kind=='branch':
     layer=lightcols[a[:2]][a[2]]
     if sign>0:layer.add(o.id)
     else:
      layer.remove(o.id)
      if not layer:del lightcols[a[:2]][a[2]]
      if not lightcols[a[:2]]:del lightcols[a[:2]]
    self.index_updates+=1
   self.pending=[]
  else:
   soil_sites=defaultdict(list);lightcols=defaultdict(lambda:defaultdict(list));crowd=Counter();owners=defaultdict(Counter)
   for o in self.nodes.values():
    a=key(o.pos);crowd[a]+=1;owners[a][o.tree]+=1
    if o.kind=='root':soil_sites[a].append(o.id)
    if o.kind=='branch':lightcols[a[:2]][a[2]].append(o.id)
   self.index_scans+=len(self.nodes);self.pending=[]
  W={};L={}
  for a,ids in soil_sites.items():W.update(self.memoalloc(soil(a,t,self.stress),ids))
  for xy,layers in lightcols.items():
   left=sunlight(xy,t,self.stress)
   for z,ids in sorted(layers.items(),reverse=True):
    s=min(left,4*len(ids));L.update(self.memoalloc(s,ids));left-=s
  return W,L,crowd,owners,lightcols
 def choose(self,o,kind,heading,t,crowd,owners,columns,occupied):
  spec=self.specs[o.tree];orig=spec['origin'];opts=[]
  if kind=='trunk':
   changes=[(0,0,2),(0,0,1)]+[(x,y,2)for x,y in DIR]
  elif kind=='root':
   changes=[(x,y,z)for x,y in DIR for z in (-1,0)]
  else:changes=[(x,y,z)for x,y in DIR for z in (0,1,2)]
  for dx,dy,dz in changes:
   p=add(o.pos,(dx,dy,dz))
   if p in occupied:continue
   rx,ry,rz=(p[i]-orig[i]for i in range(3))
   if kind=='root':
    if not -spec['root']<=rz<0 or max(abs(rx),abs(ry))>spec['root']:continue
   else:
    if rz>spec['height'] or max(abs(rx),abs(ry))>spec['width']+1:continue
   a=key(p);other=sum(owners[a].values())-owners[a][o.tree];around=sum(crowd[add(a,d)]for d in ((0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)))
   sun=max(0,sunlight(a[:2],t,self.stress)-sum(4*len(v)for z,v in columns.get(a[:2],{}).items()if z>a[2]))
   hx,hy=DIR[heading];align=dx*hx+dy*hy
   if kind=='root':score=5*soil(a,t,self.stress)-3*around-8*other+6*align-2*abs(dz+1)
   elif kind=='trunk':score=4*sun-5*around-12*other+9*dz-10*(abs(dx)+abs(dy))-2*(abs(rx)+abs(ry))
   else:score=5*sun-4*around-15*other+9*align+3*dz-2*(abs(rx)+abs(ry))
   # stable per-individual tie-break, no ambient random state
   tie=(o.tree*31+sum((j+7)*v for j,v in enumerate(o.pos))*17+(dx+2)*19+(dy+2)*13+(dz+2)*7)%23
   opts.append((score,tie,p,changes.index((dx,dy,dz))))
  if not opts:return None
  _,_,p,m=max(opts)
  dx,dy,_=changes[m];h=heading if (dx,dy)==(0,0) else DIR.index((dx,dy))
  return p,h
 def step(self,t):
  start=self.budget();loss=[0,0]
  if t in (90,140):
   for j in (5,6):
    q=self.cut(t,j);loss=[a+b for a,b in zip(loss,q)]
  # frozen flight arrivals; no same tick relay
  for a,b,k,v in self.flights:
   assert a in self.nodes and b in self.nodes and (self.nodes[a].parent==b or self.nodes[b].parent==a)
   setattr(self.nodes[b],k,getattr(self.nodes[b],k)+v)
  self.flights=[]
  W,L,crowd,owners,columns=self.field(t);water=sum(W.values());photo=0;spill=0;photos={};spills={}
  for i,v in W.items():self.nodes[i].w+=v
  for i,v in L.items():
   o=self.nodes[i];p=min(max(0,o.w-10),v);o.w-=p;o.c+=3*p;photo+=p
   if p:photos[i]=p
  for o in self.nodes.values():
   v=max(0,o.w-100);spill+=v;o.w=min(100,o.w)
   if v:spills[o.id]=v
  children=defaultdict(list)
  for o in self.nodes.values():children[o.parent].append(o.id)
  # candidate bud decisions are evaluated against the previous spatial snapshot.
  # reservations serialize conflicting endpoints; commit only resource-paid births.
  occupied={o.pos for o in self.nodes.values()};frozen=set(occupied);proposals=[];counts=Counter((o.tree,o.kind)for o in self.nodes.values())
  for o in list(self.nodes.values()):
   if t-o.born<self.specs[o.tree]['interval'] or o.w<4 or o.c<12:continue
   kids=[self.nodes[i] for i in children[o.id]];s=self.specs[o.tree]
   if o.kind=='trunk':
    if not any(a.kind=='trunk' for a in kids) and o.pos[2]<s['height']:proposals.append((o,'trunk',0,o.depth+1,o.heading))
    b=sum(a.kind=='branch' for a in kids)
    if (o.pos[2]>=4 or o.id in self.wounds) and b<2:proposals.append((o,'branch',1,1,(s['phase']+o.depth*3+b*4)%8))
   elif o.kind=='branch':
    same=[a for a in kids if a.kind=='branch' and a.order==o.order]
    if not same and o.depth<3+(s['width']//3):proposals.append((o,'branch',o.order,o.depth+1,o.heading))
    if o.order<3 and o.depth>=2 and not any(a.order>o.order for a in kids):proposals.append((o,'branch',o.order+1,1,(o.heading+(-2 if o.id%2 else 2))%8))
   elif o.kind=='root':
    if not kids and o.depth<s['root']:proposals.append((o,'root',o.order,o.depth+1,o.heading))
    if o.order==0 and o.depth>=2 and not any(a.order==1 for a in kids):proposals.append((o,'root',1,1,(o.heading+2)%8))
  paid=0;born=[];blocked=0;new_nodes=[];choices=[]
  own=[(Counter(),defaultdict(Counter),defaultdict(lambda:defaultdict(list)),set()) for _ in self.specs]
  for o in self.nodes.values():
   c,ow,col,occ=own[o.tree];a=key(o.pos);c[a]+=1;ow[a][o.tree]+=1;occ.add(o.pos)
   if o.kind=='branch':col[a[:2]][a[2]].append(o.id)
  # rotate tree preference to avoid a fixed tree priority at shared occupied endpoints.
  for o,k,order,depth,h in sorted(proposals,key=lambda x:(not (x[1]=='branch' and (x[0].id in self.wounds or x[0].id in self.regrowth)),(x[0].tree+t)%len(self.specs),x[0].id,x[2],x[1])):
   cap={'trunk':16,'branch':180,'root':35+self.specs[o.tree]['root']*2}[k]
   is_regrowth=k=='branch' and (o.id in self.wounds or o.id in self.regrowth)
   if k=='branch' and not is_regrowth:cap=max(0,cap-self.reservation[o.tree])
   if counts[o.tree,k]>=cap or o.w<4 or o.c<12:continue
   q=self.choose(o,k,h,t,crowd,owners,columns,frozen)
   if q is None or q[0] in occupied:blocked+=1;continue
   p,h2=q
   alt=self.choose(o,k,h,t,*own[o.tree]);self.counterfactual[k,'different' if alt!=q else 'same']+=1
   choices.append([o.id,k,h,list(p),h2,list(alt[0]) if alt else None,alt[1] if alt else None])
   h=h2;o.w-=4;o.c-=12;paid+=1;occupied.add(p);counts[o.tree,k]+=1
   i=self.spawn(o.tree,o.id,k,p,order,depth,t,h,2,8);born.append(i);new_nodes.append(asdict(self.nodes[i]))
   if is_regrowth:
    self.regrowth.add(i);self.reservation[o.tree]=max(0,self.reservation[o.tree]-1)
    if o.id in self.wounds:self.wounds.remove(o.id)
  # transport along original edges, not newly made edges in this epoch.
  # Each donor splits from its post-growth stock; all flights arrive next tick.
  for i,o in sorted(self.nodes.items()):
   if o.born==t and t>0:continue
   for k in ('w','c'):
    targets=[]
    if (k=='w' and o.kind=='root') or (k=='c' and o.kind in ('branch','trunk')):
     if o.parent>=0:targets=[o.parent]
     if k=='c':targets.extend(a for a in children[i] if self.nodes[a].kind=='trunk' or (self.nodes[a].kind=='branch' and (t-self.nodes[a].born<16 or a in self.regrowth)))
    else:
     targets=[a for a in children[i] if (self.nodes[a].kind!='root')==(k=='w')]
    if not targets:continue
    reserve=8 if k=='w' else 12
    send=min(64,max(0,getattr(o,k)-reserve));shares=allocate(send,targets)
    setattr(o,k,getattr(o,k)-send)
    self.flights.extend((i,a,k,v)for a,v in shares.items()if v)
  end=self.budget()
  assert end==[start[0]-loss[0]+water-photo-2*paid-spill,start[1]-loss[1]+3*photo-4*paid],(t,start,end,loss)
  assert all(o.w>=0 and o.c>=0 and (o.parent<0 or o.parent in self.nodes and self.nodes[o.parent].tree==o.tree and o.parent<o.id)for o in self.nodes.values())
  assert len({o.pos for o in self.nodes.values()})==len(self.nodes)
  assert not (self.dead & self.nodes.keys())
  digest=hashlib.sha256(json.dumps([[asdict(o)for o in self.nodes.values()],self.flights],sort_keys=True,separators=(',',':')).encode()).hexdigest()
  self.audit.append(dict(t=t,water=W,light=L,photos=photos,spills=spills,births=new_nodes,choices=choices,flights=self.flights[:],reservation=dict(self.reservation),digest=digest))
  self.ledger.append(dict(t=t,start=start,end=end,loss=loss,water=water,photo=photo,spill=spill,paid=paid,born=born,blocked=blocked,live=len(self.nodes),flight_count=len(self.flights)))
 def snapshot(self,t):
  self.snap[str(t)]={'nodes':[asdict(o)for o in self.nodes.values()],'flights':self.flights[:]}
 def run(self,ticks=180):
  self.snapshot(0)
  for t in range(1,ticks+1):
   self.step(t)
   if t in (20,45,65,89,90,101,125,139,140,160,ticks):self.snapshot(t)
  return dict(specs=self.specs,snapshots=self.snap,ledger=self.ledger,cuts=self.cuts,next_id=self.next,dead=sorted(self.dead),audit=self.audit,counterfactual={'/'.join(k):v for k,v in self.counterfactual.items()})
def main():
 p=argparse.ArgumentParser();p.add_argument('--ticks',type=int,default=180);p.add_argument('--n',type=int,default=12);p.add_argument('--spacing',type=int,default=9);a=p.parse_args()
 for stress in (False,True):
  results=[]
  for shared in (False,True):
   f=Forest(stress,shared,a.spacing,a.n);start=time.perf_counter();r=f.run(a.ticks);sec=time.perf_counter()-start;results.append(r)
   print(stress,shared,'seconds',round(sec,3),'live',len(f.nodes),'births',f.next,'cuts',[(c['tree'],len(c['removed']))for c in f.cuts],'reuse',f.hits,f.miss,'field_visits',f.index_scans,f.index_updates,flush=True)
  assert results[0]==results[1]
  (D/'results'/('stress.json' if stress else 'normal.json')).write_text(json.dumps(r,separators=(',',':')))
  print('EXACT direct/shared',stress,flush=True)
if __name__=='__main__':main()
