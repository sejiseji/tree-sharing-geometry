"""G08: sampled 3D ring attachment contract on original TSG meshes.
Old centre sockets remain embedded; new buds reference explicit surface vertices.
"""
from pathlib import Path
import sys,json,math,hashlib,collections,itertools
sys.path.insert(0,str(Path(__file__).parent/'source'))
from organ_codec import decode
D=Path(__file__).parent
R=json.loads((D/'source/registry.json').read_text());B=json.loads((D/'source/buds.json').read_text())
NAMES=('broad','open','lean')
ROLES=('trunk','root_flare','branch','leaf')
STREAM={r:decode((D/'source'/(r+'.tsgo')).read_bytes()) for r in ROLES}
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(dot(a,a))
def unit(a):
 n=norm(a);return mul(a,1/n) if n>1e-12 else (0.,0.,1.)
def center(v):return tuple(sum(p[k] for p in v)/len(v) for k in range(3))
def cell(p):return tuple(math.floor(x/.25) for x in p)
Z=(0.,0.,1.)
def flag(i,j,s):return 1. if i in range(1,9) or i==0 and j<=1 else 1+.025*s
def source(name):
 r=R[name];w=r['wood_layout'];out=[]
 for i,(pa,sl,l,p,n,k) in enumerate(w):
  role='trunk' if i==0 else 'root_flare' if i<9 else 'branch';j=0 if i==0 else 1 if i<9 else 9
  off=r['channels'][role]['v0']+p-w[j][3];v=STREAM[role][0]
  rings=[v[off+h*k:off+(h+1)*k] for h in range(n)];cs=[center(q) for q in rings]
  rad=[sum(math.dist(a,c) for a in q)/k for c,q in zip(cs,rings)]
  out.append(dict(id=i,parent=pa,slot=sl,level=l,role=role,rings=rings,cs=cs,rad=rad,n=n,k=k))
 return out
def old_vertex(old,st,i,j,k):
 a=old[i];c=a['cs'][j];return add(c,mul(sub(a['rings'][j][k],c),flag(i,j,st[i])))
def old_radius(old,st,i,j):return old[i]['rad'][j]*flag(i,j,st[i])
def source_metrics(old):
 gaps=[];over=[]
 for a in old[9:]:
  p=old[a['parent']];gaps.append(math.dist(a['cs'][0],p['cs'][a['slot']]))
  if a['rad'][0]>p['rad'][a['slot']]+1e-6:over.append(a['id'])
 return {'embedded_connections':len(gaps),'max_initial_center_gap_m':max(gaps),'initial_over_support':over}
def geom(old,st,new):
 # Parent-before-child identity; angles stay fixed, surface anchor is recomputed.
 out={}
 for i,a in sorted(new.items()):
  p,j,k=a['parent'],a['slot'],a['vertex']
  anchor=old_vertex(old,st,p,j,k) if p<len(old) else out[p]['rings'][j][k]
  v=tuple(a['direction']);n=tuple(a['normal'])
  cs=[add(anchor,add(mul(v,.72*t),add(mul(n,.20*t*(1-t)),mul(Z,.13*t*t)))) for t in (h/6 for h in range(7))]
  rings=[];rads=[]
  for h,c in enumerate(cs[:a['end']+1]):
   tangent=unit(sub(cs[min(6,h+1)],cs[max(0,h-1)]));ref=Z if abs(dot(tangent,Z))<.95 else (1.,0.,0.)
   u=unit(cross(tangent,ref));vv=unit(cross(tangent,u));r=a['radius']/1000*(1-.35*h/6)
   rings.append([add(c,mul(add(mul(u,math.cos(math.tau*k/10)),mul(vv,math.sin(math.tau*k/10))),r)) for k in range(10)]);rads.append(r)
  out[i]={'anchor':anchor,'centers':cs[:a['end']+1],'rings':rings,'radii':rads}
 return out
def port(old,st,ng,new,p,j,k):
 if p<len(old):
  c=old[p]['cs'][j];a=old_vertex(old,st,p,j,k);return a,unit(sub(a,c)),old_radius(old,st,p,j)
 g=ng[p];a=g['rings'][j][k];return a,unit(sub(a,g['centers'][j])),g['radii'][j]
def descendants(old,c):
 dead={c}
 for a in old:
  if a['parent'] in dead:dead.add(a['id'])
 return dead
def drawkey(name,t,b):return int.from_bytes(hashlib.sha256(f'{name}:{t}:{b}'.encode()).digest()[:8],'big')
def existing_ports(name,old,dead):
 w=B[name]['wound'];near=sorted((b for b in B[name]['buds'] if b['live'] and b['slot']!=w['slot'] and math.dist(b['world'],w['world'])>=.12),key=lambda b:(math.dist(b['world'],w['world']),b['id']))
 assert near
 a=near[0];lat={'parent':a['host'],'slot':a['slot'],'vertex':a['vertex'],'lineage':'pruned','ready':999,'wait':0,'source_bud':a['id']}
 buds={'cut-bud':lat}
 prim=[a for a in old if a['level']==1 and a['id'] not in dead]
 prim.sort(key=lambda a:(-a['rad'][0],a['id']))
 for a in prim[:3]:
  used={q['slot'] for q in old if q['parent']==a['id']};slots=[j for j in range(2,a['n']-1) if j not in used]
  if not slots:continue
  j=slots[0];p=a['cs'][j];v=unit(add((p[0],p[1],0),mul(Z,.4)))
  k=max(range(a['k']),key=lambda k:dot(sub(a['rings'][j][k],p),v))
  buds[f'old-{a["id"]}']=dict(parent=a['id'],slot=j,vertex=k,lineage='retained',ready=2,wait=0,source_bud=None)
 return buds
def pure_phase(old_st,available,root):
 return not root and 0<=old_st<4 and available
def run(name,old,easy,cut_tick,mode):
 n=len(old);dead=descendants(old,B[name]['cut']);st=[0]*n;ow=[0]*n;new={};buds=existing_ports(name,old,dead);wounds=[];events=[];history=[];nextid=n+1000;cache={};counts=[0,0];recut=None;primary=None
 occupied_static=[(a['id'],c) for a in old for c in a['cs']]
 for t in range(24):
  evt=[]
  if t==cut_tick:
   for i in dead:st[i]=-1
   w=B[name]['wound'];wounds.append({'kind':'old','parent':w['host'],'slot':w['slot'],'vertex':w['vertex']})
   buds['cut-bud']['ready']=t+1;evt.append({'kind':'old_cut','id':B[name]['cut'],'deleted':sorted(dead)})
  # Cut newly grown branch only after reaching the threshold at the actual cut ring.
  before=geom(old,st,new)
  if primary is not None and recut is None:
   a=new[primary]
   if a['end']>=5 and before[primary]['radii'][4]>=.05:
    a['end']=4;a['wounded']=True
    killed=set()
    for i,q in sorted(new.items()):
     if q['parent']==primary and q['slot']>=4 or q['parent'] in killed:killed.add(i)
    for i in killed:del new[i]
    buds={k:b for k,b in buds.items() if b['parent'] not in killed and not (b['parent']==primary and b['slot']>=4)}
    wounds.append({'kind':'new','parent':primary,'slot':4,'vertex':-1});recut=t
    # Pre-existing latent bud created at birth, one ring before cut.
    key=f'near-{primary}';assert key in buds and buds[key]['slot']==3
    buds[key]['ready']=t+1;evt.append({'kind':'recut','id':primary,'slot':4,'radius':before[primary]['radii'][4],'deleted':sorted(killed)})
  ng=geom(old,st,new);pre_st=st[:];pre_new={i:a.copy() for i,a in new.items()};pre_buds={k:a.copy()for k,a in buds.items()}
  pp=[];indices=list(range(n))
  if mode=='reverse':indices.reverse()
  for i in indices:
   a=old[i];p,sl=a['parent'],a['slot']
   can=(i==0 or p>=0 and st[p]>=0 and old_radius(old,st,i,0)*((1+.025*(st[i]+1))/(1+.025*st[i]))<=old_radius(old,st,p,sl)+1e-6) if st[i]>=0 else False
   key=(st[i],can,1<=i<9)
   if mode=='cache' and key in cache:ok=cache[key];counts[1]+=1
   else:
    ok=pure_phase(*key);counts[0]+=1
    if mode=='cache':cache[key]=ok
   if ok:pp.append({'kind':'old_rad','id':i,'wait':ow[i],'cost':[2,1]})
  for i,a in sorted(new.items(),reverse=mode=='reverse'):
   if a['wounded']:continue
   if a['end']<6:pp.append({'kind':'new_long','id':i,'wait':a['wait'],'cost':[1,2]})
   else:
    _,_,support=port(old,st,ng,new,a['parent'],a['slot'],a['vertex'])
    nr=min(75,a['radius']+8,math.floor(support*1000))
    if nr>a['radius']:pp.append({'kind':'new_rad','id':i,'wait':a['wait'],'cost':[2,1],'radius':nr})
  used_sites={(a['parent'],a['slot'],a['vertex']) for a in new.values()}
  for key,b in sorted(buds.items(),reverse=mode=='reverse'):
   p,j,k=b['parent'],b['slot'],b['vertex']
   if b['ready']>t or p<n and st[p]<0 or p>=n and (p not in ng or j>=len(ng[p]['rings'])-1):continue
   if any(w['parent']==p and w['slot']==j for w in wounds) or (p,j,k) in used_sites:continue
   a,normv,support=port(old,st,ng,new,p,j,k)
   if support<.016:continue
   tangent=unit(cross(normv,Z));opts=[]
   for x in (-.28,0,.28):
    v=unit(add(add(normv,mul(tangent,x)),mul(Z,.45)))
    if dot(v,normv)<=0:continue
    tip=add(a,add(mul(v,.72),mul(Z,.13)));opts.append({'dir':v,'normal':normv,'cell':cell(tip)})
   shift=drawkey(name,t,key)%len(opts);opts=opts[shift:]+opts[:shift]
   pp.append({'kind':'birth','id':key,'wait':b['wait'],'cost':[2,3],'options':opts,'site':[p,j,k]})
  priority={'birth':0,'new_rad':1,'old_rad':2,'new_long':3}
  pp.sort(key=lambda a:(-a['wait'],priority[a['kind']],a['id']))
  budget=[sum(a['cost'][k]for a in pp)for k in range(2)] if easy else [max(2,2*int(.12*n)),max(3,int(.12*n)+3)]
  left=budget[:];reserved={cell(c) for i,c in occupied_static if st[i]>=0}|{tuple(a['cell'])for a in new.values()}
  grants=[];gkeys=set()
  for a in pp:
   if any(x>y for x,y in zip(a['cost'],left)):continue
   v=None
   if a['kind']=='birth':
    if len(new)+sum(x['kind']=='birth' for x in grants)>=12 or tuple(a['site']) in used_sites:continue
    v=next((q for q in a['options'] if tuple(q['cell']) not in reserved),None)
    if v is None:continue
    reserved.add(tuple(v['cell']));used_sites.add(tuple(a['site']))
   left=[x-y for x,y in zip(left,a['cost'])];gkeys.add((a['kind'],a['id']));grants.append(dict(a,chosen=v))
  for a in pp:
   k,i=a['kind'],a['id'];paid=(k,i) in gkeys
   if k=='old_rad':ow[i]=0 if paid else ow[i]+1
   elif k=='birth':buds[i]['wait']=0 if paid else buds[i]['wait']+1
   else:new[i]['wait']=0 if paid else new[i]['wait']+1
  for a in grants:
   k,i=a['kind'],a['id']
   if k=='old_rad':st[i]+=1
   elif k=='new_long':new[i]['end']=min(6,new[i]['end']+2)
   elif k=='new_rad':new[i]['radius']=a['radius']
   else:
    b=buds.pop(i);parent,j,v=b['parent'],b['slot'],b['vertex'];q=a['chosen'];oid=nextid;nextid+=1
    new[oid]=dict(id=oid,parent=parent,slot=j,vertex=v,lineage=b['lineage'],radius=12,end=1,wait=0,wounded=False,direction=q['dir'],normal=q['normal'],cell=q['cell'],born=t+1,bud=i)
    evt.append({'kind':'birth','id':oid,'bud':i,'parent':parent,'slot':j,'vertex':v,'lineage':b['lineage']})
    if i=='cut-bud':primary=oid
    # Existing latent port of this organ: it is not created at the instant of cut.
    buds[f'near-{oid}']=dict(parent=oid,slot=3,vertex=2,lineage='re-pruned' if b['lineage']=='pruned' else b['lineage'],ready=999,wait=0,source_bud=None)
  # Read actual anchors after parent radial changes (same tick commit).
  gg=geom(old,st,new);actual=[]
  for i,a in sorted(new.items()):
   g=gg[i];p,j,k=a['parent'],a['slot'],a['vertex'];expected=old_vertex(old,st,p,j,k) if p<n else gg[p]['rings'][j][k]
   assert math.dist(g['centers'][0],expected)<1e-10
   assert not any(w['parent']==p and w['slot']==j for w in wounds)
   _,_,support=port(old,st,gg,new,p,j,k);assert a['radius']/1000<=support+1e-9
   actual.append(dict(a,geometry=g))
  history.append(dict(tick=t,pre_stage=pre_st,pre_new=pre_new,pre_buds=pre_buds,budget=budget,left=left,proposals=pp,grants=grants,events=evt,stages=st[:],new=actual,wounds=[x.copy()for x in wounds],buds={k:a.copy()for k,a in buds.items()}))
  events+=evt
 return {'history':history,'events':events,'recut':recut,'primary':primary,'source_metrics':source_metrics(old),'stage_stats':counts}
def main():
 summary={};reports={}
 for name in NAMES:
  old=source(name);print(name,source_metrics(old),flush=True)
  for easy in (True,False):
   for cut_tick in (1,5):
    key=f'{name}-{"easy" if easy else "limited"}-{cut_tick}'
    a=run(name,old,easy,cut_tick,'direct');b=run(name,old,easy,cut_tick,'cache');c=run(name,old,easy,cut_tick,'reverse')
    assert a['history']==b['history']==c['history'] and a['events']==b['events']==c['events']
    final=a['history'][-1];summary[key]={'old_grown':sum(s>0 for s in final['stages']),'old_live':sum(s>=0 for s in final['stages']),'births':sum(x['kind']=='birth' for x in a['events']),'recut':a['recut'],'post_recut_birth':next((h['tick']+1 for h in a['history'] if any(x['kind']=='birth' and x['lineage']=='re-pruned' for x in h['events'])),None),'grants':sum(len(h['grants']) for h in a['history']),'cache':b['stage_stats'],'source_metrics':a['source_metrics']}
    reports[key]=a;print(key,summary[key],flush=True)
 (D/'summary.json').write_text(json.dumps(summary,indent=2))
 import gzip
 with gzip.open(D/'histories.json.gz','wt',compresslevel=5) as f:json.dump(reports,f,separators=(',',':'))
 print('PASS',len(reports)*24,'tick histories',flush=True)
if __name__=='__main__':main()
