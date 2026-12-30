"""Independent PNG decoder, graph delta audit, pose membership and support check.
Does not import the Godot implementation; no third-party Python dependencies.
"""
import json,struct,zlib,math,sys,hashlib,lzma
from pathlib import Path
from collections import Counter
D=Path(__file__).parent
def png(path):
 b=path.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;chunks=[]
 while i<len(b):
  n,typ=struct.unpack_from('>I4s',b,i);p=b[i+8:i+8+n];assert zlib.crc32(typ+p)==struct.unpack_from('>I',b,i+8+n)[0];i+=12+n
  if typ==b'IHDR':w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',p)
  if typ==b'IDAT':chunks.append(p)
  if typ==b'IEND':break
 assert depth==8 and color in (2,6) and not inter
 k=3 if color==2 else 4;stride=w*k;data=zlib.decompress(b''.join(chunks));assert len(data)==h*(stride+1)
 out=bytearray();prev=bytearray(stride)
 def paeth(a,b,c):
  p=a+b-c;x=abs(p-a);y=abs(p-b);z=abs(p-c)
  return a if x<=y and x<=z else (b if y<=z else c)
 for y in range(h):
  f=data[y*(stride+1)];r=bytearray(data[y*(stride+1)+1:(y+1)*(stride+1)])
  if f:
   for j in range(stride):
    a=r[j-k] if j>=k else 0;b=prev[j];c=prev[j-k] if j>=k else 0
    r[j]=(r[j]+(a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255
  out.extend(r);prev=r
 return w,h,k,out
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return [x-y for x,y in zip(a,b)]
def length(a):return math.sqrt(dot(a,a))
def tiles(r,w,t):
 if len(r)!=4:return set()
 return {x+y*(w//t) for y in range(r[1],r[3])for x in range(r[0],r[2])}
def project_point(q,view,fov,w,h):
 q=sub(q,view[0]);x,y,z=[dot(q,v)for v in view[1:]];z=-z
 if z<=0:return None
 f=h/(2*math.tan(math.radians(fov)/2))
 return w/2+f*x/z,h/2-f*y/z,z
def read_runtime(res):
 p=res/'runtime.json'
 return json.loads(p.read_bytes() if p.exists() else lzma.decompress(p.with_suffix('.json.xz').read_bytes()))
def run(name):
 d=json.loads((D/'inputs'/f'{name}.json').read_text());res=D/'results'/name;a=read_runtime(res)
 w,h,t=a['width'],a['height'],a['tile'];previous={};last_anchor=None;s=Counter();max_diff_ratio=0.;rows=[];actual_max=0
 class Counterexample(Exception):pass
 for r in a['rows']:
  i=r['index'];obs=r['observation'];
  if obs.get('reset'):previous={};last_anchor=None
  nodes={int(n[0]):n for n in d['snapshots'][str(int(obs['tick']))]['nodes']}
  keys={k:[n,nodes[n[2]][4],max(0,min(8,obs['tick']-n[6]))] for k,n in nodes.items()if n[3]=='branch'}
  records={int(e['id']):e for e in r['records']}
  assert records.keys()==keys.keys()
  for k,e in records.items():assert json.loads(e['key'])==keys[k],(i,k,'wrong geometry identity')
  born=keys.keys()-previous.keys();removed=previous.keys()-keys.keys()
  changed={k for k in previous.keys()&keys.keys()if json.loads(previous[k]['key'])!=keys[k]}
  assert (len(born),len(removed),len(changed))==(r['birth'],r['removed'],r['changed'])
  assert r['fresh']==(last_anchor!=r['anchor'])
  expected_reused=0 if r['fresh'] else len(keys.keys()&previous.keys())-len(changed)
  assert r['reused']==expected_reused and r['rebuilt']==len(keys)-expected_reused
  dirty=set();unknown=False
  if not r['fresh']:
   for k in keys.keys()&previous.keys()-changed:assert records[k]['r']==previous[k]['r']
   for k in born|removed|changed:
    for group in (previous,records):
     if k in group:
      box=group[k]['r'];unknown|=len(box)==1;dirty|=tiles(box,w,t)
   assert r['dirty_pixels']==(-1 if unknown else len(dirty)*t*t)
  else:assert r['dirty_pixels']==-1
  if 0<i<11:
   l=png(res/f'leaf-only-{i-1:03d}.png');rr=png(res/f'leaf-only-{i:03d}.png');assert l[:3]==rr[:3]
   kk=l[2];temporal=0;outside_old=outside_new=0
   old_only=set().union(*(tiles(previous[q]['r'],w,t) for q in removed|changed))
   new_only=set().union(*(tiles(records[q]['r'],w,t) for q in born|changed))
   for z in range(0,len(l[3]),kk):
    if l[3][z:z+3]!=rr[3][z:z+3]:
     temporal+=1;x=z//kk%w;y=z//kk//w
     tile=(x//t)+(y//t)*(w//t)
     assert tile in dirty,(name,i,'temporal pixel escaped',x,y)
     outside_old+=tile not in old_only;outside_new+=tile not in new_only
   assert temporal<=r['dirty_pixels'];s['temporal_frames']+=1;s['temporal_diff_pixels']+=temporal;s['temporal_pixel_positions']+=w*h
   r['temporal_diff_pixels']=temporal;r['outside_old_only']=outside_old;r['outside_new_only']=outside_new
   s['outside_old_only']+=outside_old;s['outside_new_only']+=outside_new
  last_anchor=r['anchor'];previous=records
  anchor=r['anchor_transform'];view=r['view_transform'];fov=r['view_fov']
  assert length(sub(anchor[0],view[0]))<=.25+.00002
  assert abs(float(r['anchor_fov'])-fov)<=.25+.00002
  angle=math.acos(max(-1,min(1,(sum(dot(a,b)for a,b in zip(anchor[1:],view[1:]))-1)/2)))
  assert angle<=.0065,angle # report tolerance accounts for exported float basis
  selected=set();counts=Counter();s['groups']+=len(keys);s['born']+=len(born);s['removed']+=len(removed);s['changed']+=len(changed);s['reused']+=r['reused'];s['rebuilt']+=r['rebuilt']
  for k,e in records.items():
   box=e['r'];mode=int(e['level']);counts[mode]+=1
   if len(box)==1:assert mode==0;continue
   points=[]
   for mask in range(8):
    q=[e['hi'][j] if (mask>>j)&1 else e['lo'][j]for j in range(3)]
    xyz=project_point(q,view,fov,w,h);assert xyz is not None
    points.append(xyz);s['corner_checks']+=1
   xl=min(q[0]for q in points);xh=max(q[0]for q in points);yl=min(q[1]for q in points);yh=max(q[1]for q in points)
   if xh>0 and yh>0 and xl<w and yl<h:
    assert len(box)==4,(i,k,'visible box missing',box)
    assert box[0]*t<=max(0,xl)+.001 and box[1]*t<=max(0,yl)+.001 and box[2]*t>=min(w,xh)-.001 and box[3]*t>=min(h,yh)-.001,(i,k,'projection escaped',box,[xl,yl,xh,yh])
   if mode:selected|=tiles(box,w,t)
  assert sorted(selected)==r['tiles'];assert r['bound']==len(selected)*t*t<=a['budget'];assert [counts[j]for j in range(4)]==r['levels']
  assert r['selected_triangles']==sum(counts[j]*[24,12,6,2][j]*4 for j in range(4))
  for j,k in counts.items():s[f'L{j}']+=k
  if obs['unsupported']:assert not selected and counts[0]==len(keys)
  left=png(res/f'direct-{i:03d}.png');right=png(res/f'selected-{i:03d}.png');assert left[:3]==right[:3] and left[:2]==(w,h)
  k=left[2];diff=0;outside=0;maxdelta=0;channel_sum=0
  for z in range(0,len(left[3]),k):
   x=z//k%w;y=z//k//w
   ds=[abs(left[3][z+j]-right[3][z+j])for j in range(3)]
   if max(ds):
    diff+=1;channel_sum+=sum(ds);maxdelta=max(maxdelta,max(ds))
    if (x//t)+(y//t)*(w//t) not in selected:outside+=1
  assert outside==0 and diff<=r['bound'],(name,i,diff,outside,r['bound'])
  assert channel_sum/(w*h*3*255)<=r['bound']/(w*h)+1e-12
  if r['bound']:max_diff_ratio=max(max_diff_ratio,diff/r['bound'])
  if diff==0:s['exact_frames']+=1
  s['actual_diff_pixels']+=diff;s['pixel_positions']+=w*h;s['frames']+=1;s['direct_triangles']+=r['direct_triangles'];s['selected_triangles']+=r['selected_triangles'];actual_max=max(actual_max,diff)
  rows.append(dict(i=i,tick=obs['tick'],distance=obs['dist'],levels=r['levels'],bound=r['bound'],diff=diff,mean_normalized_rgb=channel_sum/(w*h*3*255),reused=r['reused'],rebuilt=r['rebuilt'],birth=r['birth'],changed=r['changed'],removed=r['removed'],temporal_diff=r.get('temporal_diff_pixels'),outside_old_only=r.get('outside_old_only'),outside_new_only=r.get('outside_new_only'),dirty=r['dirty_pixels'],invalid_projection=r['invalid_projection'],sum_area=r['sum_area'],direct=r['direct_triangles'],selected=r['selected_triangles']))
  print(name,i,'diff',diff,'bound',r['bound'],'reuse',r['reused'],flush=True)
 result=dict(counts=dict(s),max_diff_ratio=max_diff_ratio,max_diff_pixels=actual_max,rows=rows)
 (res/'audit.json').write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':
 for name in sys.argv[1:] or ['stress','scale-48']:
  print(name,run(name)['counts'],flush=True)
