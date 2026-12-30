import bpy,json,sys,hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
project=root.parent.parent.parent
sys.path.insert(0,str(project/'tsg-canopy-foundation'))
from share_blender import rows,exact_hash
bpy.ops.wm.open_mainfile(filepath=str(project/'tsg-root-foundation/results-v2/shared.blend'))
wood=next(o for o in bpy.context.scene.objects if o.get('role')=='wood')
leaf=next(o for o in bpy.context.scene.objects if o.get('role')=='leaves')
W=json.loads(wood['layout']);L=json.loads(leaf['layout'])
wv,wf,_,_,wc=rows(wood.data);lv,lf,_,_,lc=rows(leaf.data)
v=np.array(lv).reshape(-1,15,3);cent=v.mean(1)
def ancestor(t,k):
 while W[t][2]>k and W[t][0]>=0:t=W[t][0]
 return t
groups={}
for i,(twig,slot,start) in enumerate(L):groups.setdefault(ancestor(twig,2),[]).append(i)
centers={g:cent[ids].mean(0) for g,ids in groups.items()}
# Preserve distal leaves AND outermost 12% of each group's leaves, including all anchors at twig end.
tips=set()
for g,ids in groups.items():
 ds=np.linalg.norm(cent[ids]-centers[g],axis=1)
 tips.update(np.array(ids)[np.argsort(ds)[-max(1,len(ids)//8):]].tolist())
for i,(twig,slot,start) in enumerate(L):
 if slot>=W[twig][4]-1:tips.add(i)
base=[];auth=[];off=0;moves=[];attach=[]
for i,(twig,slot,start) in enumerate(L):
 g=ancestor(twig,2);ff=[[j-start for j in f] for f in lf[i*9:i*9+9]]
 n=sum(map(len,ff));cols=lc[off:off+n];off+=n
 x=v[i];a=(x[0]+x[1])/2;ld=[a,x[10],x[14],x[8]]
 rec={'id':i,'group':g,'tip':i in tips,'verts':x.tolist(),'faces':ff,'color':np.mean(cols,axis=0).tolist(),'corner_colors':cols,'lod_verts':np.array(ld).tolist(),'lod_faces':[[0,1,2],[0,2,3]]}
 base.append(rec)
 # Move non-tip leaf sockets only along the existing curved twig.
 pa,sl,level,first,nring,sides=W[twig];path=np.array(wv[first:first+nring*sides]).reshape(nring,sides,3).mean(1)
 assert slot<nring
 attach.append(float(np.linalg.norm(a-path[slot])))
 delta=np.zeros(3)
 if i not in tips:
  # Search the actual guide rather than reducing the crown globally. Keep translation within 0.11m.
  candidates=[]
  for j in range(1,nring-1):
   for f in (0,.25,.5,.75,1.):
    p=path[j]*(1-f)+path[j+1]*f;d=p-path[slot]
    if np.linalg.norm(d)<=.11:
     # Prefer densification toward group centre; retain mild rest-pose attraction to preserve variations.
     cost=np.linalg.norm((cent[i]+d)-centers[g])+.12*np.linalg.norm(d)
     candidates.append((cost,p))
  if candidates:delta=min(candidates,key=lambda k:k[0])[1]-path[slot]
 moves.append(float(np.linalg.norm(delta)))
 rr=dict(rec);rr['verts']=(x+delta).tolist();rr['lod_verts']=(np.array(ld)+delta).tolist();auth.append(rr)
assert off==len(lc)
out={'species':'camphor','wood':{'vertices':wv,'faces':wf,'colors':wc,'color_domain':'CORNER'},'base':base,'authored':auth}
(root/'model.json').write_text(json.dumps(out,separators=(',',':')))
(root/'extract-report.json').write_text(json.dumps({'leaves':len(L),'groups':len(groups),'tips':len(tips),'moved':sum(x>1e-5 for x in moves),'max_move_m':max(moves),'mean_move_m':float(np.mean(moves)),'max_source_anchor_error':max(attach),'wood_hash':exact_hash(rows(wood.data)),'leaves_hash':exact_hash(rows(leaf.data))},indent=2))
print((root/'extract-report.json').read_text())
