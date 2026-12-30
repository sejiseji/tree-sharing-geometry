"""Independent event replay, without importing simulator. Verify resource and geometric contracts."""
import json,hashlib
from pathlib import Path
from collections import defaultdict,Counter
D=Path(__file__).parent
dirs=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
def region(p):return tuple(x//2 for x in p)
def solar(x,y,t,stress):return 2 if stress and 65<=t<90 and -2<=x<=2 and -1<=y<=2 else 14
def moisture(x,y,z,t,stress):return 0 if stress and -2<=x<=2 and -2<=y<=2 and (20<=t<65 or 102<=t<125) else 10+(7*x+11*y+3*z)%7
def divide(q,ordered):
 n=len(ordered);return {i:q//n+int(k<q%n)for k,i in enumerate(sorted(ordered))}
def raster(nodes):
 soil=defaultdict(list);light=defaultdict(lambda:defaultdict(list))
 crowd=Counter();owners=defaultdict(Counter);occ=set()
 for o in nodes:
  p=tuple(o['pos']);cell=region(p);occ.add(p);crowd[cell]+=1;owners[cell][o['tree']]+=1
  if o['kind']=='root':soil[cell].append(o['id'])
  if o['kind']=='branch':light[cell[:2]][cell[2]].append(o['id'])
 return soil,light,crowd,owners,occ
def inputs(nodes,t,stress):
 soil,light,*_=raster(nodes)
 W={};L={}
 for cell,ids in soil.items():W.update(divide(moisture(*cell,t,stress),ids))
 for xy,layers in light.items():
  remain=solar(*xy,t,stress)
  for z in sorted(layers,reverse=True):
   ids=layers[z];q=min(remain,len(ids)*4);remain-=q;L.update(divide(q,ids))
 return W,L
def best(o,k,h,spec,t,stress,r):
 _,light,crowd,owners,occ=r
 if k=='trunk':offsets=[(0,0,1),(0,0,2)]+[(x,y,2)for x,y in dirs]
 else:offsets=[(x,y,z)for x,y in dirs for z in ((-1,0)if k=='root' else (0,1,2))]
 best_key=None;choice=None
 for dx,dy,dz in offsets:
  x,y,z=[o['pos'][i]+v for i,v in enumerate((dx,dy,dz))];p=(x,y,z)
  if p in occ:continue
  rx,ry,rz=[p[i]-spec['origin'][i]for i in range(3)]
  if k=='root':
   if rz>=0 or rz< -spec['root'] or abs(rx)>spec['root'] or abs(ry)>spec['root']:continue
  elif rz>spec['height'] or abs(rx)>spec['width']+1 or abs(ry)>spec['width']+1:continue
  a,b,c=region(p);density=crowd[a,b,c]+crowd[a+1,b,c]+crowd[a-1,b,c]+crowd[a,b+1,c]+crowd[a,b-1,c];other=sum(v for j,v in owners[a,b,c].items()if j!=o['tree'])
  sun=max(0,solar(a,b,t,stress)-4*sum(len(v)for hgt,v in light[a,b].items()if hgt>c))
  hx,hy=dirs[h];align=dx*hx+dy*hy
  if k=='root':q=5*moisture(a,b,c,t,stress)-3*density-8*other+6*align-2*abs(dz+1)
  elif k=='trunk':q=4*sun-5*density-12*other+9*dz-10*(abs(dx)+abs(dy))-2*(abs(rx)+abs(ry))
  else:q=5*sun-4*density-15*other+9*align+3*dz-2*(abs(rx)+abs(ry))
  tie=(o['tree']*31+17*sum((j+7)*v for j,v in enumerate(o['pos']))+(dx+2)*19+(dy+2)*13+(dz+2)*7)%23
  rank=(q,tie,p)
  if best_key is None or best_key<rank:best_key=rank;choice=(p,h if dx==dy==0 else dirs.index((dx,dy)))
 return choice
def check(path,stress):
 d=json.loads(path.read_text());n={o['id']:o for o in d['snapshots']['0']['nodes']};fl=[];dead=set();maxid=max(n);changed=Counter();count=Counter();last_cut={};wounds=set();regrowth=set();reservation=Counter()
 def total(j,r):return sum(o[r]for o in n.values()if o['tree']==j)+sum(v for a,b,k,v in fl if k==r and n[a]['tree']==j)
 for A,row in zip(d['audit'],d['ledger']):
  t=A['t'];assert t==row['t'];start=[sum(total(j,k)for j in range(12))for k in ('w','c')];assert start==row['start'];loss=[0,0];perloss=defaultdict(lambda:[0,0])
  for cut in (c for c in d['cuts']if c['t']==t):
   victim=cut['root'];ids=set(cut['removed']);j=cut['tree']
   descendants={victim}
   for i in sorted(n):
    if n[i]['parent'] in descendants:descendants.add(i)
   assert ids==descendants and n[victim]['parent']==cut['host'] and n[victim]['kind']=='branch' and n[victim]['tree']==j
   gone=[sum(n[i][k]for i in ids)for k in ('w','c')]
   for a,b,k,v in fl:
    if a in ids or b in ids:gone[k=='c']+=v;count['cancelled_flights']+=1
   fl=[(a,b,k,v)for a,b,k,v in fl if a not in ids and b not in ids]
   assert gone==cut['loss'];loss=[a+b for a,b in zip(loss,gone)];perloss[j]=gone
   dead.update(ids)
   for i in ids:del n[i]
   last_cut[j]=(t,cut['host']);wounds.add(cut['host']);regrowth-=ids;reservation[j]+=len(ids)
  assert loss==row['loss']
  for a,b,k,v in fl:
   assert a in n and b in n and n[a]['tree']==n[b]['tree'] and v>0
   n[b][k]+=v;count['arrivals']+=1
  fl=[];W,L=inputs(n.values(),t,stress);assert W=={int(i):q for i,q in A['water'].items()} and L=={int(i):q for i,q in A['light'].items()}
  for i,q in W.items():n[i]['w']+=q
  photos={};spills={}
  for i,q in L.items():
   p=min(max(0,n[i]['w']-10),q)
   if p:photos[i]=p
   n[i]['w']-=p;n[i]['c']+=p*3
  for i,o in n.items():
   q=max(0,o['w']-100);o['w']-=q
   if q:spills[i]=q
  assert photos=={int(i):q for i,q in A['photos'].items()} and spills=={int(i):q for i,q in A['spills'].items()}
  assert sum(W.values())==row['water'] and sum(photos.values())==row['photo'] and sum(spills.values())==row['spill']
  frozen=raster(n.values());own=[raster(o for o in n.values()if o['tree']==j)for j in range(12)];occupied=set(frozen[-1])
  assert len(A['births'])==len(A['choices'])==row['paid']
  old_ids=set(n);counts=Counter((o['tree'],o['kind']) for o in n.values())
  for b,choice in zip(A['births'],A['choices']):
   i,k,h,p,h2,alt,ah=choice;o=n[i];assert i in old_ids
   assert best(o,k,h,d['specs'][o['tree']],t,stress,frozen)==(tuple(p),h2)
   alternative=best(o,k,h,d['specs'][o['tree']],t,stress,own[o['tree']])
   assert alternative==(tuple(alt),ah)if alt is not None else alternative is None
   changed[k,'same' if alternative==(tuple(p),h2)else 'different']+=1
   assert b['id']>maxid and b['id']not in dead and b['parent']==i and b['tree']==o['tree'] and b['born']==t and b['pos']==p and b['heading']==h2 and b['kind']==k
   assert tuple(p)not in occupied and o['w']>=4 and o['c']>=12 and b['w']==2 and b['c']==8
   is_regrowth=k=='branch' and (i in wounds or i in regrowth)
   cap={'trunk':16,'branch':180,'root':35+d['specs'][o['tree']]['root']*2}[k]
   if k=='branch' and not is_regrowth:cap=max(0,cap-reservation[o['tree']])
   assert counts[o['tree'],k]<cap;counts[o['tree'],k]+=1
   if is_regrowth:
    regrowth.add(b['id']);reservation[o['tree']]=max(0,reservation[o['tree']]-1);wounds.discard(i)
   occupied.add(tuple(p));o['w']-=4;o['c']-=12;maxid=b['id'];n[maxid]=b.copy();count['births']+=1
   if o['tree'] in last_cut and last_cut[o['tree']][1]==i:count['new_at_cut_host']+=1
  assert dict(reservation)=={int(k):v for k,v in A['reservation'].items()}
  # Reconstruct exact transport policy from post-debit snapshot, not just its total.
  kids=defaultdict(list)
  for i in sorted(old_ids):kids[n[i]['parent']].append(i)
  expected=[]
  for i in sorted(old_ids):
   o=n[i]
   for k in ('w','c'):
    dest=[]
    if (k=='w' and o['kind']=='root') or (k=='c' and o['kind'] in ('branch','trunk')):
     if o['parent']>=0:dest=[o['parent']]
     if k=='c':dest.extend(a for a in kids[i] if n[a]['kind']=='trunk' or (n[a]['kind']=='branch' and (t-n[a]['born']<16 or a in regrowth)))
    else:dest=[a for a in kids[i]if (n[a]['kind']!='root')==(k=='w')]
    if dest:
     v=min(64,max(0,o[k]-(8 if k=='w'else 12)))
     expected.extend([i,a,k,q]for a,q in divide(v,dest).items()if q)
  assert A['flights']==expected
  assert all(counts[j,'branch']+reservation[j]<=180 for j in range(12))
  sent=Counter()
  for a,b,k,v in A['flights']:
   assert a in old_ids and b in old_ids and v>0 and n[a]['tree']==n[b]['tree'] and (n[a]['parent']==b or n[b]['parent']==a)
   sent[a,k]+=v;fl.append((a,b,k,v));count['flights']+=1
  for (i,k),v in sent.items():
   assert v<=64 and n[i][k]-v>=(8 if k=='w' else 12);n[i][k]-=v
  assert all(o['w']>=0 and o['c']>=0 and (o['parent']<0 or o['parent'] in n and n[o['parent']]['tree']==o['tree'])for o in n.values())
  end=[sum(total(j,k)for j in range(12))for k in ('w','c')]
  assert row['end']==end and row['live']==len(n) and len(fl)==row['flight_count']
  digest=hashlib.sha256(json.dumps([list(n.values()),fl],sort_keys=True,separators=(',',':')).encode()).hexdigest()
  assert digest==A['digest'],(t,digest,A['digest'])
  if str(t)in d['snapshots']:assert d['snapshots'][str(t)]['nodes']==list(n.values()) and d['snapshots'][str(t)]['flights']==[list(f)for f in fl]
  count['organ_ticks']+=len(n);count['ticks']+=1
 assert sorted(dead)==d['dead'] and maxid+1==d['next_id']
 assert d['counterfactual']=={'/'.join(k):v for k,v in changed.items()}
 print(path.name,dict(count),d['counterfactual'],flush=True)
 return dict(count),d['counterfactual']
if __name__=='__main__':
 res={f:check(D/'results'/f'{f}.json',f=='stress')for f in ('normal','stress')}
 (D/'results/verification.json').write_text(json.dumps(res,indent=2))
