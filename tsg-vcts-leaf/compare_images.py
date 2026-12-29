import sys,struct,zlib,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tsg-canopy-foundation'))
from pixels import read_png
p=Path('results-v2')
bg=(232,229,220)
def rgba(file):
 shape,pix=read_png(file);assert shape[2]==4;return shape,pix
def color(x):
 return tuple((x[i]*x[3]+bg[i]*(255-x[3])+127)//255 for i in range(3))
def compare(name):
 (w,h,_),a=rgba(p/(name+'-direct.png'));_,b=rgba(p/(name+'-adaptive.png'))
 mask=[i for i in range(w*h) if a[4*i+3] or b[4*i+3]]
 xs=[i%w for i in mask];ys=[i//w for i in mask];bbox=(min(xs),min(ys),max(xs)+1,max(ys)+1)
 ae=0;mx=0;alpha=0;change=0;overlap=union=0
 for i in mask:
  v=a[4*i:4*i+4];q=b[4*i:4*i+4]
  d=[abs(x-y) for x,y in zip(color(v),color(q))]
  ae+=sum(d);mx=max(mx,*d);alpha+=abs(v[3]-q[3]);change+=any(d)
  overlap+=min(v[3],q[3]);union+=max(v[3],q[3])
 return dict(roi_pixels=len(mask),bbox=bbox,changed=change,mae_rgb=ae/(3*len(mask)),max_rgb=mx,alpha_mae=alpha/len(mask),soft_silhouette_iou=overlap/union)
names=['near','mid','far','telephoto','far_reverse','near_return']
metrics={n:compare(n) for n in names}
(p/'image-metrics.json').write_text(json.dumps(metrics,indent=2));print(json.dumps(metrics,indent=2))
# Pair crops shown at equal magnification; different rows deliberately use different zoom so users can inspect.
W=880;H=1000;canvas=bytearray(bg*(W*H))
for j,n in enumerate(['near','mid','far']):
 x0,y0,x1,y1=metrics[n]['bbox'];w=x1-x0;h=y1-y0;factor=min(390/w,305/h)
 dw=round(w*factor);dh=round(h*factor)
 for k,mode in enumerate(['direct','adaptive']):
  (sw,sh,_),data=rgba(p/(n+'-'+mode+'.png'));left=k*440+(440-dw)//2;top=j*333+(333-dh)//2
  for y in range(dh):
   sy=min(y1-1,y0+int(y/factor))
   for x in range(dw):
    sx=min(x1-1,x0+int(x/factor));t=4*(sy*sw+sx);i=3*((y+top)*W+x+left)
    canvas[i:i+3]=bytes(color(data[t:t+4]))
def chunk(tag,buf):return struct.pack('>I',len(buf))+tag+buf+struct.pack('>I',zlib.crc32(tag+buf)&0xffffffff)
raw=b''.join(b'\0'+canvas[i:i+W*3] for i in range(0,len(canvas),W*3))
(p/'lod-comparison.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
