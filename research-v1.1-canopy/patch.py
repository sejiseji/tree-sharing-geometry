# Reuse the tested schema/mesh/shader geometry helper definitions, but not the first-pass build.
from pathlib import Path
exec((Path(__file__).resolve().parent/'build.py').read_text().split("bpy.ops.object.select_all(action='SELECT')")[0])
# Existing calibrated model and its alpha atlas; dense patches are local material replacement,
# not a claim that the corresponding true crown volume is solid.
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
meta=json.loads((path/'build.json').read_text())
report={}
for label, ls in [('Base',base),('Auth',auth)]:
 im=bpy.data.images.load(str(path/('atlas-'+label+'.png')),check_existing=False);W,H=im.size
 data=np.empty(W*H*4,np.float32);im.pixels.foreach_get(data);atlas=data.reshape(H,W,4)[::-1,:,3];bpy.data.images.remove(im)
 T=96;pad=2;step=T+2*pad;cols=math.ceil(math.sqrt(len(groups)))
 opaque=Acc();cut=Acc();counts={'opaque_patches':0,'cutout_patches':0,'discarded_patches':0,'groups_with_opaque':0,'atlas_opaque_area':0.,'atlas_retained_area':0.}
 for j,(g,ids) in enumerate(groups.items()):
  detail=meta['variants'][label]['groups'][j];assert detail['group']==g
  if not detail['porous']:continue
  l=[ls[i] for i in ids];p=np.concatenate([np.array(x['verts']) for x in l]);c,b,r=shape(p);col=np.mean([x['color'] for x in l],axis=0).tolist()
  tx=(j%cols)*step;ty=(j//cols)*step;tile=atlas[ty+pad:ty+pad+T,tx+pad:tx+pad+T]
  before=counts['opaque_patches']
  def point(u,v):
   phi=math.pi*(v-.5);theta=2*math.pi*(u-.5)
   return c+b@(r*np.array([math.cos(phi)*math.cos(theta),math.cos(phi)*math.sin(theta),math.sin(phi)]))
  def coverage(u,U,v,V):
   x=max(0,int(math.floor(u*(T-1))));X=min(T,int(math.ceil(U*(T-1)))+1)
   y=max(0,int(math.floor((1-V)*(T-1))));Y=min(T,int(math.ceil((1-v)*(T-1)))+1)
   return float(np.mean(tile[y:Y,x:X]>=.5))
  def emit(u,U,v,V,dense):
   a=opaque if dense else cut
   ps=[point(u,v),point(U,v),point(U,V),point(u,V)]
   fs=[]
   if v>1e-6:fs.append([0,1,2])
   if V<1-1e-6:fs.append([0,2,3])
   if not fs:return
   if dense:uv=[[0,0]]*4;color=[col[0]*.94,col[1]*.94,col[2]*.94,col[3]]
   else:
    uv=[[(tx+pad+.5+q*(T-1))/W,1-(ty+pad+.5+(1-s)*(T-1))/H] for q,s in [(u,v),(U,v),(U,V),(u,V)]];color=col
   a.add(ps,fs,color,g,uv)
  # Base 5×10 cells, adaptive 2× split for a mixed patch only when the children include at least
  # two definitely empty/dense regions. This preserves holes without blindly increasing triangles.
  def classify(u,U,v,V,split):
   rho=coverage(u,U,v,V);area=(U-u)*(V-v)
   if rho<=.025:counts['discarded_patches']+=1;return
   if rho>=.90:
    counts['opaque_patches']+=1;counts['atlas_opaque_area']+=area;counts['atlas_retained_area']+=area;emit(u,U,v,V,True);return
   if split:
    m=(u+U)/2;n=(v+V)/2;parts=[(u,m,v,n),(m,U,v,n),(u,m,n,V),(m,U,n,V)]
    rhos=[coverage(*q) for q in parts]
    if sum(a<=.025 or a>=.90 for a in rhos)>=2:
     for q in parts:classify(*q,False)
     return
   counts['cutout_patches']+=1;counts['atlas_retained_area']+=area;emit(u,U,v,V,False)
  for a in range(5):
   for z in range(10):classify(z/10,(z+1)/10,a/5,(a+1)/5,True)
  if counts['opaque_patches']>before:counts['groups_with_opaque']+=1
 counts['opaque_triangles']=opaque.write('PatchSolid'+label);counts['cutout_triangles']=cut.write('PatchCut'+label)
 report[label]=counts;print(label,counts,flush=True)
bpy.ops.export_scene.gltf(filepath=str(path/'patch.glb'),export_format='GLB',use_selection=True,export_animations=False)
(path/'patch.json').write_text(json.dumps(report,indent=2))
