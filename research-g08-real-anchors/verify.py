"""Independent replay of stored G08 states; does not import model.py."""
import json,gzip,math,sys,hashlib,itertools
from pathlib import Path
D=Path(__file__).parent;sys.path.insert(0,str(D/'source'))
from organ_codec import decode
reg=json.loads((D/'source/registry.json').read_text());budsource=json.loads((D/'source/buds.json').read_text())
with gzip.open(D/'histories.json.gz','rt')as f:reports=json.load(f)
V={r:decode((D/'source'/(r+'.tsgo')).read_bytes())[0]for r in ['trunk','root_flare','branch']}
def mean(pts):return [math.fsum(p[i] for p in pts)/len(pts)for i in range(3)]
def location(c,v,s):return [x+(y-x)*s for x,y in zip(c,v)]
def radius(r,c):return math.fsum(math.dist(v,c)for v in r)/len(r)
def cube(p):return tuple(int(math.floor(x*4))for x in p)
stats=dict(ticks=0,proposals=0,grants=0,old_support=0,old_ring_centroids=0,surface_anchors=0,new_ring_checks=0,births=0,recuts=0,re_growth=0,max_surface_error_m=0.,max_embedded_error_m=0.,max_ring_center_error_m=0.,max_anchor_motion_m=0.)
def data(name):
 rr=reg[name];w=rr['wood_layout'];res=[]
 for i,(pa,sl,lev,p,n,k)in enumerate(w):
  channel='trunk' if i==0 else 'root_flare' if i<9 else 'branch';base=w[0 if i==0 else 1 if i<9 else 9][3]
  off=rr['channels'][channel]['v0']+p-base;points=V[channel][off:off+n*k]
  rings=[points[i:i+k]for i in range(0,len(points),k)];cs=[mean(r)for r in rings];rad=[radius(r,c)for r,c in zip(rings,cs)]
  res.append((pa,sl,cs,rings,rad))
  if i>=9:
   gap=math.dist(cs[0],res[pa][2][sl]);assert gap<1e-6
   stats['max_embedded_error_m']=max(stats['max_embedded_error_m'],gap)
  # Check homothetic rings at maximum factor, not just the abstract assertion.
  for j,(c,r)in enumerate(zip(cs,rings)):
   f=1 if 1<=i<9 or i==0 and j<=1 else 1.1
   cc=mean([location(c,v,f) for v in r]);err=math.dist(c,cc);assert err<1e-12
   stats['old_ring_centroids']+=1;stats['max_ring_center_error_m']=max(stats['max_ring_center_error_m'],err)
 return res
def scale(i,j,s):return 1 if 1<=i<9 or i==0 and j<2 else 1+s/40
def support(S,st,i,j):return S[i][4][j]*scale(i,j,st[i])
def source_anchor(S,st,p,j,k):return location(S[p][2][j],S[p][3][j][k],scale(p,j,st[p]))
sources={name:data(name)for name in reg}
for name in ('broad','open','lean'):
 S=sources[name];N=len(S);source_b=budsource[name];cut=source_b['cut'];dead=set()
 for i,(p,j,*_) in enumerate(S):
  if i==cut or p in dead:dead.add(i)
 for regime,ct in itertools.product(('easy','limited'),(1,5)):
  case=f'{name}-{regime}-{ct}';v=reports[case];prev=[0]*N;pn={};prev_geom={};ow=[0]*N;first=None;recut=None
  for row in v['history']:
   t=row['tick'];assert t==stats.get('case_ticks',0)%24;stats['case_ticks']=stats.get('case_ticks',0)+1
   expected=prev[:]
   if t==ct:
    for i in dead:expected[i]=-1
    ec=next(e for e in row['events']if e['kind']=='old_cut');assert set(ec['deleted'])==dead and ec['id']==cut
   st=row['pre_stage'];assert st==expected
   pre={int(i):a for i,a in row['pre_new'].items()}
   recuts=[e for e in row['events']if e['kind']=='recut']
   if recuts:
    e=recuts[0];i=e['id'];assert i==first and i in pn and recut is None and e['slot']==4
    assert pn[i]['end']>=5 and pn[i]['geometry']['radii'][4]>=.05 and abs(e['radius']-pn[i]['geometry']['radii'][4])<1e-12
    assert pre[i]['end']==4 and pre[i]['wounded'];recut=t;stats['recuts']+=1
   p=row['proposals'];rank={'birth':0,'new_rad':1,'old_rad':2,'new_long':3}
   assert p==sorted(p,key=lambda z:(-z['wait'],rank[z['kind']],z['id']))
   oldexpected=set()
   for i,(pa,j,*_) in enumerate(S):
    if 1<=i<9 or not 0<=st[i]<4:continue
    if i==0 or support(S,st,pa,j)+1e-6>=S[i][4][0]*(1+(st[i]+1)/40):oldexpected.add(i)
   assert {x['id']for x in p if x['kind']=='old_rad'}==oldexpected
   assert all(x['wait']==ow[x['id']] for x in p if x['kind']=='old_rad')
   budget=row['budget'];expect=[sum(z['cost'][i]for z in p)for i in range(2)]if regime=='easy' else [max(2,2*int(.12*N)),max(3,int(.12*N)+3)]
   assert budget==expect
   space={cube(c)for i,a in enumerate(S)if st[i]>=0 for c in a[2]}|{tuple(a['cell'])for a in pre.values()}
   sites={(a['parent'],a['slot'],a['vertex'])for a in pre.values()};paid=[0,0];win=[];birthslots=0
   for a in p:
    k=a['kind'];assert a['cost']=={'birth':[2,3],'old_rad':[2,1],'new_rad':[2,1],'new_long':[1,2]}[k]
    if any(paid[i]+a['cost'][i]>budget[i]for i in range(2)):continue
    opt=None
    if k=='birth':
     b=row['pre_buds'][a['id']];assert b['ready']<=t and b['wait']==a['wait']
     assert a['site']==[b[q]for q in ('parent','slot','vertex')]
     assert all(not(w['parent']==b['parent'] and w['slot']==b['slot'])for w in row['wounds'])
     if len(pre)+birthslots>=12 or tuple(a['site'])in sites:continue
     opt=next((q for q in a['options']if tuple(q['cell']) not in space),None)
     if opt is None:continue
     birthslots+=1;space.add(tuple(opt['cell']));sites.add(tuple(a['site']))
    paid=[paid[i]+a['cost'][i]for i in range(2)];win.append(dict(a,chosen=opt))
   assert row['grants']==win and row['left']==[budget[i]-paid[i]for i in range(2)]
   chosen={(z['kind'],z['id'])for z in win}
   for i in oldexpected:ow[i]=0 if ('old_rad',i)in chosen else ow[i]+1
   nxt=[s+int(('old_rad',i)in chosen)for i,s in enumerate(st)]
   assert row['stages']==nxt
   for i,s in enumerate(nxt):
    if i<9 or s<0:continue
    pa,j,*_=S[i];assert support(S,nxt,i,0)<=support(S,nxt,pa,j)+1e-6;stats['old_support']+=1
   new={a['id']:a for a in row['new']};births=[e for e in row['events']if e['kind']=='birth'];assert {e['id']for e in births}==set(new)-set(pre);assert len(births)==birthslots
   for e in births:
    a=new[e['id']];assert a['radius']==12 and a['end']==1 and a['born']==t+1;assert ('birth',e['bud'])in chosen
    if e['bud']=='cut-bud':
     first=e['id'];b=row['pre_buds']['cut-bud'];direct=next(q for q in source_b['buds']if q['id']==b['source_bud'])
     assert direct['live']and math.dist(direct['world'],source_b['wound']['world'])>=.12
    if e['lineage']=='re-pruned':assert recut is not None and t>recut and e['parent']==first and e['slot']==3;stats['re_growth']+=1
   for i,a in new.items():
    if i in pre:
     b=pre[i];long=('new_long',i)in chosen;rad=('new_rad',i)in chosen
     assert a['end']==min(6,b['end']+2) if long else a['end']==b['end']
     assert a['radius']==next(z['radius']for z in win if z['kind']=='new_rad' and z['id']==i) if rad else a['radius']==b['radius']
    p0,j,k=a['parent'],a['slot'],a['vertex'];g=a['geometry']
    if p0<N:assert nxt[p0]>=0;anchor=source_anchor(S,nxt,p0,j,k);sup=support(S,nxt,p0,j)
    else:
     parent=new[p0]['geometry'];anchor=parent['rings'][j][k];sup=parent['radii'][j]
    assert all(not(w['parent']==p0 and w['slot']==j)for w in row['wounds'])
    gap=math.dist(anchor,mean(g['rings'][0]));assert gap<2e-12 and math.dist(anchor,g['anchor'])<2e-12
    assert a['radius']/1000<=sup+1e-9
    stats['surface_anchors']+=1;stats['max_surface_error_m']=max(stats['max_surface_error_m'],gap)
    # Independently reconstruct guide coordinates and conic section sizes.
    for j2,(c,r)in enumerate(zip(g['centers'],g['rings'])):
     f=j2/6;expectedc=[anchor[k2]+a['direction'][k2]*.72*f+a['normal'][k2]*.20*f*(1-f)+(0.13*f*f if k2==2 else 0)for k2 in range(3)]
     rr=a['radius']/1000*(1-.35*f)
     assert math.dist(expectedc,c)<2e-12 and math.dist(mean(r),c)<2e-12
     assert max(abs(math.dist(x,c)-rr)for x in r)<2e-12;stats['new_ring_checks']+=1
    if i in prev_geom:stats['max_anchor_motion_m']=max(stats['max_anchor_motion_m'],math.dist(anchor,prev_geom[i]))
   prev=nxt;pn=new;prev_geom={i:a['geometry']['anchor']for i,a in new.items()}
   stats['ticks']+=1;stats['proposals']+=len(p);stats['grants']+=len(win);stats['births']+=len(births)
  assert (recut is not None)==(regime=='easy') and recut==v['recut']
assert stats['ticks']==288 and stats['recuts']==6 and stats['re_growth']==6
(D/'verify.json').write_text(json.dumps(stats,indent=2));print('INDEPENDENT REPLAY PASS',json.dumps(stats))
