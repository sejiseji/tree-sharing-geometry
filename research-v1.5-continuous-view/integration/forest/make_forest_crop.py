"""Visualize actual Godot captured pixels with union support and difference overlay."""
import bpy,numpy as np,json,sys,struct,zlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];p=Path(args[0]);out=Path(args[1]);i=int(args[2]);d=p/'cedar';a=json.loads((d/'forest-runtime.json').read_text());row=a['rows'][i];T=a['tile'];W,H=a['width'],a['height']
def read(f):
 im=bpy.data.images.load(str(f),check_existing=False);im.colorspace_settings.name='Non-Color';w,h=im.size;v=np.empty(w*h*4,np.float32);im.pixels.foreach_get(v);bpy.data.images.remove(im);return np.rint(np.clip(v.reshape(h,w,4)[::-1,:,:3],0,1)*255).astype(np.uint8)
def png(path,a):
 h,w=a.shape[:2]
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 raw=b''.join(b'\0'+r.tobytes() for r in a)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
lo=read(d/f'forest-direct-{i:03d}.png');hi=read(d/f'forest-selected-{i:03d}.png')
mask=np.zeros((H,W),bool)
for x,y,X,Y in row['rects']:mask[y*T:Y*T,x*T:X*T]=1
diff=(lo!=hi).any(axis=2);assert not (diff&~mask).any()
fg=(np.max(abs(lo.astype(np.int16)-lo[0,0].astype(np.int16)),axis=2)>8)|(np.max(abs(hi.astype(np.int16)-hi[0,0].astype(np.int16)),axis=2)>8)|mask
ys,xs=np.nonzero(fg);x=max(0,xs.min()-5);X=min(W,xs.max()+6);y=max(0,ys.min()-5);Y=min(H,ys.max()+6)
overlay=hi.copy()
overlay[mask]=np.rint(overlay[mask].astype(float)*.55+np.array([255.,228.,87.])*.45).astype(np.uint8)
overlay[diff]=[224,53,133]
for label,im in [('direct',lo),('selected',hi),('overlay',overlay)]:png(out/f'{label}-crop.png',im[y:Y,x:X])
png(out/'selected-full.png',hi)
(out/'crop.json').write_text(json.dumps({'index':i,'crop_box':[int(x),int(y),int(X),int(Y)],'levels':row['levels'],'bound':int(mask.sum()),'actual_changed':int(diff.sum()),'sum_bound':row['sum_part_bounds'],'budget':int(W*H*a['budget_fraction']),'distance':row['observation']['d'],'selected_triangles':row['triangle_cost'],'direct_triangles':4*a['costs'][0]},indent=2))
