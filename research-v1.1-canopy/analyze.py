import bpy,numpy as np,json,struct,zlib
from pathlib import Path
from collections import deque
root=Path(__file__).resolve().parent; species=['camphor','pine','ginkgo','cedar']
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);im.colorspace_settings.name='Non-Color';w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
 return np.clip(np.rint(a.reshape(h,w,4)[::-1,:,:3]*255),0,255).astype(np.uint8)
def png(path,a):
 h,w=a.shape[:2]
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 raw=b''.join(b'\x00'+row.tobytes() for row in a)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,4))+chunk(b'IEND',b''))
def fg(a,bg):return np.max(abs(a.astype(np.int16)-bg),axis=2)>8
def bounds(m,pad=6):
 y,x=np.where(m);return max(0,y.min()-pad),min(m.shape[0],y.max()+pad+1),max(0,x.min()-pad),min(m.shape[1],x.max()+pad+1)
def thumb(a,b,H=340,W=340):
 y,Y,x,X=b;a=a[y:Y,x:X];h,w=a.shape[:2];scale=min((H-10)/h,(W-10)/w);HH=max(1,int(h*scale));WW=max(1,int(w*scale))
 o=np.zeros((H,W,3),np.uint8);o[:]=a[0,0] if y==0 else [163,196,232];o[(H-HH)//2:(H-HH)//2+HH,(W-WW)//2:(W-WW)//2+WW]=a[np.minimum((np.arange(HH)/scale).astype(int),h-1)[:,None],np.minimum((np.arange(WW)/scale).astype(int),w-1)[None,:]];return o
def max_component(mask):
 # actual 4-connected region, bounded by the false-filled pixels.
 h,w=mask.shape;ids=set(np.flatnonzero(mask).tolist());largest=0
 while ids:
  stack=[ids.pop()];n=0
  while stack:
   j=stack.pop();n+=1
   for k in (j-w,j+w,j-1 if j%w else -1,j+1 if j%w!=w-1 else -1):
    if k in ids:ids.remove(k);stack.append(k)
  largest=max(largest,n)
 return largest
def metrics(ref,q,wood,component=False):
 bg=ref[0,0].astype(np.int16);r=fg(ref,bg);m=fg(q,bg);w=fg(wood,bg)
 leaf=r&~w;ml=m&~w
 if not leaf.any():return None
 y,Y,x,X=bounds(leaf,4);roi=np.zeros_like(r);roi[y:Y,x:X]=True;roi&=~w
 sky=roi&~r;hit=sky&m;missing=roi&r&~m
 return {'iou':float((leaf&ml).sum()/max(1,(leaf|ml).sum())),'sky_lost':float(hit.sum()/max(1,sky.sum())),'leaf_opened':float(missing.sum()/max(1,(roi&r).sum())),'largest_new_occlusion_px':max_component(hit) if component else 0}
summ={};rows=[];rows2=[];motion_bounds={}
for s in species:
 p=root/s; native=p/'native';patch=p/'patch-native'
 md=json.loads((p/'build.json').read_text());pa=json.loads((p/'patch.json').read_text())
 static=[]
 for dist in [28,65]:
  for v in range(3):
   for phase in [0,21]:
    prefix=f'{dist}-{v}-{phase}-';W=read(native/(prefix+'WoodBase.png'))
    for variant in ['Base','Auth']:
     ref=read(native/(prefix+'Full'+variant+'.png'))
     for mode,folder in [('Far',native),('Mixed',native),('Patch',patch)]:
      m=metrics(ref,read(folder/(prefix+mode+variant+'.png')),W)
      static.append(dict(distance=dist,view=v,phase=phase,variant=variant,mode=mode,**m))
 # Full-detail authoring comparison should be explicit and not treated as an approximation error.
 base=read(native/'28-0-0-FullBase.png');auth=read(native/'28-0-0-FullAuth.png');far=read(native/'28-0-0-FarAuth.png');mixed=read(native/'28-0-0-MixedAuth.png');prox=read(patch/'28-0-0-PatchAuth.png')
 bg=base[0,0].astype(np.int16);b=bounds(np.any(np.stack([fg(a,bg) for a in [base,auth,far,mixed,prox]]),axis=0),8)
 rows.append(np.concatenate([thumb(a,b) for a in [base,auth,far,prox]],axis=1))
 rows2.append(np.concatenate([thumb(a,b) for a in [auth,mixed,prox]],axis=1))
 # 40 paired consecutive view frames, same world camera, same wind time.
 motion=[]
 mmask=np.zeros((720,720),bool)
 for i in range(40):
  mdir=patch/'motion';ref=read(mdir/f'FullAuth_{i:04d}.png');W=read(mdir/f'WoodBase_{i:04d}.png')
  for mode in ['FarAuth','MixedAuth','PatchAuth']:
   a=read(mdir/f'{mode}_{i:04d}.png');m=metrics(ref,a,W,True);motion.append(dict(frame=i,mode=mode,**m))
   if mode=='PatchAuth':mmask|=fg(a,ref[0,0].astype(np.int16))|fg(ref,ref[0,0].astype(np.int16))
 motion_bounds[s]=bounds(mmask,8)
 bench=json.loads((patch/'metrics.json').read_text())['benchmarks'];oldbench=json.loads((native/'metrics.json').read_text())['benchmarks']
 def summarize(items,keys):
  out={}
  for row in items:
   key=':'.join(str(row[k]) for k in keys);out.setdefault(key,[]).append(row)
  return {k:{'n':len(v),'iou_mean':float(np.mean([r['iou'] for r in v])),'sky_lost_mean':float(np.mean([r['sky_lost'] for r in v])),'sky_lost_max':float(max(r['sky_lost'] for r in v)),'leaf_opened_mean':float(np.mean([r['leaf_opened'] for r in v])),'max_connected_false_sky_px':int(max(r['largest_new_occlusion_px'] for r in v))} for k,v in out.items()}
 def bench_summary(rows):
  out={}
  for x in rows:out.setdefault(x['mode']+':'+str(x['shadow']),[]).append(x['gpu_ms'])
  return {k:[min(v),max(v)] for k,v in out.items()}
 summ[s]={'full_detail_comparison_28m':metrics(base,auth,read(native/'28-0-0-WoodBase.png')),'static':summarize(static,['distance','variant','mode']),'motion':summarize(motion,['mode']),'gpu_ms':bench_summary(bench),'initial_gpu_ms':bench_summary(oldbench),'triangles':{v:{**md['variants'][v]['triangles'],'patch':md['variants'][v]['triangles']['Solid']+pa[v]['opaque_triangles']+pa[v]['cutout_triangles']} for v in ['Base','Auth']},'patch':pa,'cores':{v:md['variants'][v]['opaque_cores'] for v in ['Base','Auth']}}
 (p/'image-audit.json').write_text(json.dumps({'static':static,'motion':motion},indent=2))
 print(s,json.dumps({'patch_AUTH':pa['Auth']['opaque_patches'],'28m':summ[s]['static']['28:Auth:Patch'],'motion_far':summ[s]['motion']['FarAuth'],'motion_patch':summ[s]['motion']['PatchAuth'],'GPU':{k:v for k,v in summ[s]['gpu_ms'].items() if k.split(':')[0] in ['FarAuth','MixedAuth','PatchAuth']}}),flush=True)
png(root/'comparison-four.png',np.concatenate(rows,axis=0));png(root/'comparison-proxies.png',np.concatenate(rows2,axis=0))
(root/'summary.json').write_text(json.dumps(summ,indent=2))
# Native motion crops: 4 species rows, two columns full and patch, all 40 actual matched frames.
out=root/'motion-composite';out.mkdir(exist_ok=True)
for i in range(40):
 arr=[]
 for s in species:
  m=root/s/'patch-native/motion';arr.append(np.concatenate([thumb(read(m/f'{mode}_{i:04d}.png'),motion_bounds[s],H=300,W=360) for mode in ['FullAuth','PatchAuth']],axis=1))
 png(out/f'frame_{i:04d}.png',np.concatenate(arr,axis=0))
print('PASS visual audit and contact sheets')
