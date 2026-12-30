import json, pathlib, struct, zlib, bpy, numpy as np
base=pathlib.Path(__file__).resolve().parent
def image(p):
 im=bpy.data.images.load(str(p),check_existing=False);im.colorspace_settings.name='Non-Color'
 w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
 return np.rint(np.clip(a.reshape(h,w,4)[::-1,:,:3],0,1)*255).astype(np.uint8)
def png(path,a):
 h,w,_=a.shape
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 raw=b''.join(b'\0'+x.tobytes() for x in a)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
def render(label,folder,sp,i):
 out=base/folder/sp;r=json.load(open(out/'runtime.json'))
 row=r['rows'][i];T=r['tile'];W=r['width'];H=r['height']
 a=image(out/f'direct-{i:03d}.png');b=image(out/f'selected-{i:03d}.png')
 delta=np.max(np.abs(a.astype(np.int16)-b.astype(np.int16)),axis=2)>0
 mask=np.zeros((H,W),bool)
 for x,y,X,Y in row['rects']:mask[y*T:Y*T,x*T:X*T]=True
 assert mask.any() and not np.any(delta&~mask)
 ys,xs=np.nonzero(mask);x0=max(0,int(xs.min())-6);x1=min(W,int(xs.max())+7);y0=max(0,int(ys.min())-6);y1=min(H,int(ys.max())+7)
 # Support overlay, rendered direct image remains untouched in panel 1.
 tint=a.copy();tint[mask]=np.rint(.68*tint[mask]+.32*np.array([35,175,190])).astype(np.uint8)
 eroded=mask.copy()
 eroded[1:,:]&=mask[:-1,:];eroded[:-1,:]&=mask[1:,:];eroded[:,1:]&=mask[:,:-1];eroded[:,:-1]&=mask[:,1:]
 tint[mask&~eroded]=[0,111,133]
 diff=np.full_like(a,[218,226,232]);diff[mask]=[182,220,225];diff[delta]=[220,60,29]
 canvas=np.full((640,1480,3),[246,248,250],np.uint8)
 for j,im in enumerate((a,b,tint,diff)):
  x=26+j*365;y=175;panel_w=340;panel_h=340
  canvas[y-1:y+panel_h+1,x-1:x+panel_w+1]=[154,174,183]
  canvas[y:y+panel_h,x:x+panel_w]=[255,255,255]
  crop=im[y0:y1,x0:x1]
  scale=max(1,min(panel_w//crop.shape[1],panel_h//crop.shape[0]))
  crop=np.repeat(np.repeat(crop,scale,0),scale,1)
  h,w=crop.shape[:2];left=x+(panel_w-w)//2;top=y+(panel_h-h)//2
  canvas[top:top+h,left:left+w]=crop
 # Crop dimensions shown separately; full-image absolute screen percentage is unchanged by this visualization.
 png(base/'media'/f'{label}-base.png',canvas)
 info={'title':f'{sp.upper()}   |   L{row["level"]}   |   Free-view support envelope',
       'subtitle':f'Real Godot view {i} / {row["observation"]["d"]:.0f} m / FOV {row["camera_fov"]:.1f} deg / 720 x 720 pixels',
       'footer':f'Projected support <= {row["bound"]:,} px ({100*row["bound"]/(W*H):.3f}%)  |  Actual changed {int(delta.sum()):,} px  |  Outside support: 0 px',
       'legend':f'All panels show the same {x1-x0} x {y1-y0} px crop, nearest-neighbour enlarged. Cyan: conservative support. Orange: actual RGB difference > 0.',
       'label':label,'source':folder,'crop':[x0,y0,x1,y1],'index':i,'species':sp}
 (base/'media'/f'{label}.json').write_text(json.dumps(info,indent=2));print(info)
render('cedar-L2','results','cedar',14)
# Choose visible L3 with largest measured change in the independently verified held test.
held=json.load(open(base/'results-held-Tight'/'audit.json'))['species']['cedar']['stats']
i=max((v for v in held if v['level']==3 and v['bound']>0),key=lambda v:v['changed_px'])['i']
render('cedar-L3','results-held-Tight','cedar',i)
