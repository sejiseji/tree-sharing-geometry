"""Read GLB attributes directly (stdlib only). Group keys are phase UV2, not plant IDs.
For each triangle all three UV2 phase keys must coincide. If not, group rectangles
cannot be claimed to enclose its interior and extraction fails closed."""
import sys, pathlib, mmap, struct, json, hashlib, math
from collections import defaultdict
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(__file__).parent/'results'
spec=['camphor','cedar','pine','ginkgo']
levels=[['FullAuth'],['FarAuth'],['SolidAuth','PatchSolidAuth','PatchCutAuth'],['SparseAuth']]
mapping={name:l for l,row in enumerate(levels) for name in row}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def update(box,p):
 if box is None:return [list(p),list(p)]
 for i in range(3):box[0][i]=min(box[0][i],p[i]);box[1][i]=max(box[1][i],p[i])
 return box
def join(a,b):
 if a is None:return [b[0][:],b[1][:]]
 return [[min(a[0][i],b[0][i]) for i in range(3)],[max(a[1][i],b[1][i]) for i in range(3)]]
def extract(path):
 stats=[];group=[{} for _ in range(4)]
 with path.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
  assert mm[:4]==b'glTF';jlen=struct.unpack_from('<I',mm,12)[0];j=json.loads(mm[20:20+jlen]);bo=20+jlen+8
  assert mm[bo-4:bo]==b'BIN\x00'
  def vals(a,fmt,n):
   A=j['accessors'][a];V=j['bufferViews'][A['bufferView']]
   assert 'sparse' not in A and V.get('byteStride',n*struct.calcsize(fmt))==n*struct.calcsize(fmt)
   offset=bo+V.get('byteOffset',0)+A.get('byteOffset',0)
   length=A['count']*n*struct.calcsize(fmt)
   return memoryview(mm)[offset:offset+length].cast(fmt)
  for node in j['nodes']:
   label=node.get('name')
   if label not in mapping:continue
   assert not any(k in node for k in ('rotation','translation','scale','matrix','children','skin'))
   mode=mapping[label];tri=0;vc=0;uvmax=0.;groups={}
   for p in j['meshes'][node['mesh']]['primitives']:
    assert p.get('mode',4)==4
    attr=p['attributes'];P=vals(attr['POSITION'],'f',3);K=vals(attr['TEXCOORD_1'],'I',2);U=vals(attr['TEXCOORD_0'],'f',2)
    assert len(P)//3==len(K)//2==len(U)//2
    count=len(P)//3;keys=[None]*count
    for i in range(count):
     q=(P[i*3],P[i*3+1],P[i*3+2]);assert all(math.isfinite(x) for x in q)
     k=(K[i*2],K[i*2+1]);keys[i]=k
     y=U[i*2+1];assert math.isfinite(y);uvmax=max(uvmax,abs(y),abs(1-y))
     groups[k]=update(groups.get(k),q)
    A=j['accessors'][p['indices']];fmt={5121:'B',5123:'H',5125:'I'}[A['componentType']]
    I=vals(p['indices'],fmt,1);assert len(I)%3==0
    for i in range(0,len(I),3):
     assert keys[I[i]]==keys[I[i+1]]==keys[I[i+2]],(path,label,i,'cross-phase triangle')
    tri+=len(I)//3;vc+=count
    I.release();U.release();K.release();P.release()
   # Conservative world displacement budget: bound sum of absolute components
   # =(.24+.09)*1.17+.065+.04+(.026+.018+.025)*max(|uv.y|,|1-uv.y|).
   b=.33*1.17+.105+.069*uvmax
   assert b<=.75,(path,label,b)
   for k,v in groups.items():group[mode][k]=join(group[mode].get(k),v)
   stats.append(dict(node=label,vertices=vc,triangles=tri,groups=len(groups),uv_y_upper=uvmax,wind_l1_bound=b))
 return group,stats
for sp in spec:
 src=root/sp;allg=[{} for _ in range(4)];stats=[];hashes={}
 for fn in ('catalog.glb','patch.glb','sparse.glb'):
  p=src/fn;g,stat=extract(p);stats.extend(stat);hashes[fn]=sha(p)
  for l,gg in enumerate(g):
   for k,v in gg.items():allg[l][k]=join(allg[l].get(k),v)
 # Include every changed triangle from both modes, regardless of exact identity.
 b=[]
 for l in range(1,4):
  assert allg[l] and allg[0]
  union={}
  for d in (allg[0],allg[l]):
   for k,v in d.items():union[k]=join(union.get(k),v)
  # 0.75m includes full tested shader displacement with safety margin; .002m
  # is separate engineering world-space guard (not formally directed rounding).
  boxes=[]
  for k,v in sorted(union.items()):
   boxes.append([[x-.752 for x in v[0]],[x+.752 for x in v[1]]])
  b.append(boxes)
 for fn in ('build.json','atlas-Auth.png','atlas-Base.png'):
  hashes[fn]=sha(src/fn)
 report={'species':sp,'schema':'TSG-free-view-support/1','world_wind_pad':.75,'world_rounding_guard':.002,'source_sha256':hashes,'nodes':stats,'levels':b}
 (out/f'bounds-{sp}.json').write_text(json.dumps(report,separators=(',',':')))
 print(sp,[len(v) for v in allg],[len(v) for v in b],sum(x['triangles'] for x in stats),flush=True)
