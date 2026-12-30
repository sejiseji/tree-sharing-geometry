"""Independent replay of policy, geometry key, conservative support and real RGB comparisons."""
from pathlib import Path
import json,math,lzma,sys,statistics
from collections import Counter
from verify18 import png,tiles,project_point,dot,sub,length
D=Path(__file__).parent
def read(p):
 return json.loads(p.read_bytes() if p.exists() else lzma.decompress(p.with_suffix('.json.xz').read_bytes()))
def near(a,b):return abs(a-b)<=max(1e-5,abs(b)*1e-6)
def median(v):return sorted(v)[(len(v)-1)//2]
def score(r):return r['setup_ms']+sum(r['samples_cpu'])+sum(r['samples_gpu'])
def verify_policy(r,cal,prev,optimized,limit):
 d=r['observation'];f=r['forecast']
 if d['unsupported']:assert f['mode']=='direct' and f['reason']=='unsupported';return
 if d.get('roam'):assert f['mode']=='direct' and f['reason']=='uncertain_pose_horizon';return
 bucket=35 if d['dist']<65 else 105 if d['dist']<190 else 300
 p={}
 for m in ('direct','cert'):
  q=[x for x in cal['rows'] if x['bucket']==bucket and x['mode']==m];assert len(q)==2
  p[m]=dict(groups=q[0]['groups'],setup=(q[0]['setup_ms']+q[1]['setup_ms'])/2,render=(q[0]['render_score']+q[1]['render_score'])/2,logical=q[0]['logical_bytes'])
 ratio=r['groups']/p['direct']['groups'];n=d['frames'];ld=r['groups']*24*4*3*36;lc=int(p['cert']['logical']*ratio)
 exits=max(0,math.ceil(max((n-1)*(.0002+d['dist']*.000003)/(r.get("cell_dp",.25)-.002),(n-1)*.000003/(.006-.0001),(n-1)*.00008/(.25-.001)))-1) if optimized else 0
 pd=p['direct']['setup']*ratio+n*p['direct']['render'];pc=p['cert']['setup']*ratio*(1+exits)+n*p['cert']['render']
 # The same-tick optimization is reachable only for prior mode direct in this fixture
 # (the final two episodes both follow the unsupported direct path).
 if prev and prev['observation']['tick']==d['tick'] and prev['mode']=='direct':pd=n*p['direct']['render']
 assert near(pd,f['predicted_direct']) and near(pc,f['predicted_cert']),(pd,pc,f)
 assert (ld,lc)==(f['logical_d'],f['logical_c'])
 if optimized:assert f['predicted_exits']==exits
 reason='logical_memory' if ld>limit and lc<=limit else ('cert_memory_estimate' if lc>limit else 'amortized_score')
 expected='cert' if reason=='logical_memory' or (reason=='amortized_score' and pc<.95*pd) else 'direct'
 # The after-build logical cap can force a direct fallback.
 assert f['mode']==expected and f['reason'] in (reason,'actual_cert_memory_exceeded')
 assert r['mode']==expected or (expected=='cert' and r['mode']=='direct' and f['reason']=='actual_cert_memory_exceeded')
 if r['mode']=='cert':assert r['logical_bytes']<=limit
def screencheck(r,nodes):
 w,h,t=640,400,4;support=set();counts=Counter();corners=0
 if r['mode']=='direct':
  assert r['bound']==0 and not r['tiles'] and r['levels']==[r['groups'],0,0,0];return 0
 records={int(q['id']):q for q in r['records']};keys={i:[n,nodes[n[2]][4],max(0,min(8,r['observation']['tick']-n[6]))]for i,n in nodes.items()if n[3]=='branch'}
 assert records.keys()==keys.keys()
 a=r['plan_anchor'];v=r['view_transform'];delta=length(sub(a[0],v[0]));theta=math.acos(max(-1,min(1,(sum(dot(x,y)for x,y in zip(a[1:],v[1:]))-1)/2)))
 assert delta<=r.get("cell_dp",.25)+.00002 and theta<=.0065 and abs(r['plan_fov']-r['view_fov'])<=.25+.00002,(delta,theta)
 for i,q in records.items():
  assert json.loads(q['key'])==keys[i]
  box=q['r'];level=int(q['level']);counts[level]+=1
  if len(box)==1:assert level==0;continue
  pts=[]
  for mask in range(8):
   p=[q['hi'][j]if mask>>j&1 else q['lo'][j]for j in range(3)]
   xyz=project_point(p,v,r['view_fov'],w,h);assert xyz is not None;pts.append(xyz);corners+=1
  xl=min(p[0]for p in pts);xh=max(p[0]for p in pts);yl=min(p[1]for p in pts);yh=max(p[1]for p in pts)
  if xl<w and xh>0 and yl<h and yh>0:
   assert len(box)==4 and box[0]*t<=max(0,xl)+.001 and box[1]*t<=max(0,yl)+.001 and box[2]*t>=min(w,xh)-.001 and box[3]*t>=min(h,yh)-.001,(i,box,xl,xh,yl,yh)
  if level:support|=tiles(box,w,t)
 assert sorted(support)==r['tiles'];assert len(support)*t*t==r['bound']<=12800
 assert [counts[j]for j in range(4)]==r['levels']
 assert r['triangles']==sum(counts[j]*[24,12,6,2][j]*4 for j in range(4))
 return corners
def compare(a,b,r):
 assert a[:3]==b[:3];w,h,k,_=a;bound=set(r['tiles']);diff=0;outside=0;err=0
 for z in range(0,len(a[3]),k):
  x=z//k%w;y=z//k//w
  ds=[abs(a[3][z+j]-b[3][z+j])for j in range(3)]
  if max(ds):
   diff+=1;err+=sum(ds)
   if x//4+(y//4)*(w//4) not in bound:outside+=1
 assert outside==0 and diff<=r['bound'],(r['index'],r['mode'],diff,outside,r['bound'])
 return diff,err/(w*h*3*255)
def run(root,name):
 folder=D/root/name;cal=read(folder/'calibration/report.json');data=read(D/'inputs'/f'{name}.json')
 strategies=['direct','cert','auto']
 if (folder/'auto-fast/report.json').exists() or (folder/'auto-fast/report.json.xz').exists():strategies.append('auto-fast')
 rs={k:read(folder/k/'report.json')for k in strategies}
 assert len(cal['rows'])==12 and all(r['observation']['tick'] in (45,65)for r in cal['rows'])
 out=[];s=Counter();prev={}
 for i in range(len(rs['direct']['rows'])):
  row={k:d['rows'][i]for k,d in rs.items()};a=row['direct'];nodes={n[0]:n for n in data['snapshots'][str(a['observation']['tick'])]['nodes']}
  assert len([n for n in nodes.values()if n[3]=='branch'])==a['groups']
  original=png(folder/'direct'/f'frame-{i:02d}.png')
  rr={}
  for k,r in row.items():
   assert r['observation']==a['observation'] and r['view_transform']==a['view_transform'] and r['view_fov']==a['view_fov']
   n=r['observation']['frames'];assert all(len(r['samples_'+x])==n and all(math.isfinite(y)and y>=0 for y in r['samples_'+x])for x in ('cpu','gpu','wall'))
   for x in ('cpu','gpu','wall'):assert near(median(r['samples_'+x]),r[x+'_median_ms'])
   assert r['triangles']*108==r['logical_bytes']
   assert r['groups']==a['groups'];assert sum(r['levels'])==r['groups']
   if root!='results':
    assert r['certified_frames']+r['direct_frames']==n and r['max_bound']<=12800
    if r['mode']=='cert':assert r['certified_frames']>0
   s['corners']+=screencheck(r,nodes)
   if k in ('auto','auto-fast'):verify_policy(r,cal,prev.get(k),root!='results',rs[k]['logical_limit'])
   if k=='direct':assert all(x==0 for x in [r['projection_ms'],r['rebuild_cells']]);df,mean=0,0.
   else:df,mean=compare(original,png(folder/k/f'frame-{i:02d}.png'),r);s['pixel_positions']+=640*400;s['compares']+=1;s['diff_pixels']+=df
   rr[k]=dict(mode=r['mode'],reason=r['forecast']['reason'],score=score(r),cpu=r['cpu_median_ms'],gpu=r['gpu_median_ms'],wall=r['wall_median_ms'],wall_p95=r['wall_p95_ms'],setup=r['setup_ms'],projection=r['projection_ms'],mesh=r['mesh_ms'],cell_rebuilds=r['rebuild_cells'],logical=r['logical_bytes'],buffers=r['memory']['buffers'],rss=r['memory']['rss'],static=r['memory']['static'],video=r['memory']['video'],triangles=r['triangles'],pixel_diff=df,bound=r['bound'],mean_rgb=mean,reused_trees=r['reused_trees'],rebuilt_trees=r['rebuilt_trees'])
   s[k+'_score']+=score(r);s[k+'_triangles']+=r['triangles'];s[k+'_frames']+=n
   s[k+'_gpu_total']+=sum(r['samples_gpu']);s[k+'_cpu_total']+=sum(r['samples_cpu']);s[k+'_setup_total']+=r['setup_ms'];s[k+'_wall_total']+=r['wall_sum_ms']
  prev={k:row[k]for k in strategies}
  out.append({'i':i,'tick':a['observation']['tick'],'distance':a['observation']['dist'],'frames':n,'strategies':rr})
  print(root,name,i,rr['auto']['mode'],rr['auto']['reason'],'scores',*[round(rr[k]['score'],2)for k in row],'diff',rr['auto']['pixel_diff'],'bound',rr['auto']['bound'],flush=True)
 result=dict(counts=dict(s),rows=out)
 (folder/'audit.json').write_text(json.dumps(result,indent=2))
 return result
if __name__=='__main__':
 for root in sys.argv[1:] or ['final']:
  for name in (('scale-48',) if root=='short' else ('stress','scale-48')):print(root,name,run(root,name)['counts'],flush=True)
