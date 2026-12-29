import json,struct,zlib
from pathlib import Path
p=Path('results-approx-held');d=json.loads((p/'audit-game.json').read_text())
rows=[x for x in d['samples'] if x['label'] in ('d14-4','d50-4')]
W=1000;H=1000;bg=bytes([232,229,220]);canvas=bytearray(bg*(W*H))
for row,r in enumerate(rows):
 data=[(p/(r['label']+'-'+k+'.rgb')).read_bytes() for k in ('direct',r['choice'])]
 xs=[];ys=[]
 for n in range(960*960):
  if any(a[3*n:3*n+3]!=a[:3] for a in data):xs.append(n%960);ys.append(n//960)
 x0,y0,x1,y1=min(xs),min(ys),max(xs)+1,max(ys)+1
 w=x1-x0;h=y1-y0;scale=min(460/w,470/h)
 dw=round(w*scale);dh=round(h*scale)
 for col,a in enumerate(data):
  left=col*500+(500-dw)//2;top=row*500+(500-dh)//2
  for y in range(dh):
   sy=min(y1-1,y0+int(y/scale))
   for x in range(dw):
    sx=min(x1-1,x0+int(x/scale));src=3*(sy*960+sx);dest=3*((top+y)*W+left+x);canvas[dest:dest+3]=a[src:src+3]
def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
raw=b''.join(b'\x00'+canvas[y*W*3:(y+1)*W*3] for y in range(H))
header=struct.pack('>II',W,H)+bytes([8,2,0,0,0])
(p/'game-profile-comparison.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
