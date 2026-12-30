"""Independent audit, Blender Python NumPy only for reading PNG bitmaps.
Does not import GDScript policy or geometry extractor. Projection is direct per corner.
Actual image differences counted with zero threshold; metrics distinct from v1.2 local quality."""
import json, math, bpy, numpy as np, collections, itertools, sys
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else Path(__file__).resolve().parent/'results';caps=[1.,.010,.008,.003]
def image(p):
 im=bpy.data.images.load(str(p),check_existing=False);im.colorspace_settings.name='Non-Color'
 w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
 return np.rint(np.clip(a.reshape(h,w,4)[::-1,:,:3],0,1)*255).astype(np.int16)
def basis(camera):return np.array([camera[k] for k in ('x','y','z')],np.float64)
def corners(box):
 return np.array(list(itertools.product(*[(box[0][i],box[1][i]) for i in range(3)])),np.float64)
def actual_rects(boxes,camera,fov,w,h,tile,near):
 """Direct corner projection at actual pose, not the anchor's expanded coordinate intervals."""
 b=basis(camera);o=np.array(camera['origin']);f=h/(2*math.tan(math.radians(fov)/2))
 rects=[];mn=math.inf
 for box in boxes:
  q=(corners(box)-o)@b.T;z=-q[:,2];mn=min(mn,float(z.min()))
  if z.min()<=near:return None,mn
  qpx=np.column_stack((w/2+f*q[:,0]/z,h/2-f*q[:,1]/z))
  lo=np.maximum(qpx.min(0),0);hi=np.minimum(qpx.max(0),[w,h])
  if np.any(lo>=hi):continue
  lo=np.floor(lo/tile).astype(int);hi=np.ceil(hi/tile).astype(int)
  rects.append([*lo,*hi])
 return rects,mn
def mask_for(rects,w,h,tile):
 m=np.zeros((h//tile,w//tile),dtype=bool)
 for x,y,X,Y in rects:
  assert 0<=x<X<=w//tile and 0<=y<Y<=h//tile
  m[y:Y,x:X]=True
 return m
summary={};total=0;maxratio=0.;counter=[]
for sp in ('camphor','cedar','pine','ginkgo'):
 if not (root/sp/'runtime.json').exists():continue
 meta=json.load(open(root/f'bounds-{sp}.json'));r=json.load(open(root/sp/'runtime.json'))
 w,h,tile=r['width'],r['height'],r['tile'];DP=r['pos_radius'];DA=r['rot_radius'];DF=r['fov_radius']
 levs=collections.Counter();fresh=0;reused=0;visible_proxy=0;worst=0;accepted=0;outside=0;neg=0;checks=0;stats=[]
 for row in r['rows']:
  i=row['index'];n=row['level'];levs[n]+=1
  if row['cell']>=0:
   fresh+=bool(row['fresh']);reused+=not row['fresh']
   anchor=row['anchor'];cam=row['camera']
   dp=np.linalg.norm(np.array(cam['origin'])-np.array(anchor['origin']))
   R=basis(cam)@basis(anchor).T
   angle=math.acos(max(-1.,min(1.,(float(np.trace(R))-1)/2)))
   assert dp<=DP+1e-5 and angle<=DA+1e-4 and abs(row['camera_fov']-row['anchor_fov'])<=DF+1e-5,(sp,i,dp,angle)
   expected=min([0]+[j for j,d in enumerate(row['all_bounds'],1) if d['ok'] and d['pixels']<=math.floor(caps[j]*w*h)],key=lambda j:(r['costs'][j],j))
   assert n==expected,(sp,i,expected,n)
  else:
   assert n==0 and row['reason']=='outside_profile';neg+=1
  p=mask_for(row['rects'],w,h,tile)
  assert int(p.sum()*tile*tile)==row['bound']
  if n:
   accepted+=1;assert row['bound']<=math.floor(caps[n]*w*h)
   b,minz=actual_rects(meta['levels'][n-1],row['camera'],row['camera_fov'],w,h,tile,row['near'])
   assert b is not None,(sp,i,minz)
   exact=mask_for(b,w,h,tile)
   assert not np.any(exact&~p),(sp,i,'actual support projection outside certificate')
   checks+=len(meta['levels'][n-1])
   visible_proxy+=bool(exact.any())
  else:assert not p.any()
  a=image(root/sp/f'direct-{i:03d}.png');b=image(root/sp/f'selected-{i:03d}.png')
  dif=np.max(abs(a-b),axis=2);changed=dif>0;changed_px=int(changed.sum())
  expanded=np.repeat(np.repeat(p,tile,axis=0),tile,axis=1);out_px=int((changed&~expanded).sum())
  outside+=out_px;total+=w*h
  assert not out_px,(sp,i,'image changed outside support',out_px)
  assert changed_px<=row['bound'],(sp,i,changed_px,row['bound'])
  ratio=changed_px/max(1,row['bound']);maxratio=max(ratio,maxratio);worst=max(worst,ratio)
  stats.append({'i':i,'level':n,'bound':row['bound'],'changed_px':changed_px,'outside':out_px,'diff_gt20':int((dif>20).sum()),'mae_rgb':float(abs(a-b).mean()/255),'screen_fraction':changed_px/(w*h),'bound_fraction':row['bound']/(w*h)})
  # Explicit unsafe reuse: offscreen mode L3 uses empty support, then restore a visible near camera.
  if n==3 and row['bound']==0:
   nearrow=r['rows'][0]
   oldmask=mask_for(row['rects'],w,h,tile)
   rects,mz=actual_rects(meta['levels'][n-1],nearrow['camera'],nearrow['camera_fov'],w,h,tile,nearrow['near'])
   if rects is not None:
    missing=int((mask_for(rects,w,h,tile)&~oldmask).sum()*tile*tile)
    assert missing>0
    counter.append({'species':sp,'old_offscreen_i':i,'new_visible_i':0,'unsafe_reuse_uncovered_px':missing})
 summary[sp]={'views':len(r['rows']),'levels':dict(levs),'fresh_cells':fresh,'reused_cell_views':reused,'visible_proxy_views':visible_proxy,'admitted_views':accepted,'unsupported_direct':neg,'actual_group_projection_checks':checks,'outside_changed_px':outside,'max_changed_to_bound':worst,'stats':stats}
 print(sp,{k:v for k,v in summary[sp].items() if k!='stats'},flush=True)
report={'species':summary,'total_compared_pixels':total,'largest_changed_to_bound':maxratio,'counterexamples':counter}
(root/'audit.json').write_text(json.dumps(report,indent=2));print('PASS',total,'pixels',counter,flush=True)
