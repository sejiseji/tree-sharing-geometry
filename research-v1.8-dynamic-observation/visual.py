from verify import png,tiles,read_runtime
from pathlib import Path
import struct,zlib,json
D=Path(__file__).parent
def write(path,w,h,b):
 def chunk(tag,x):return struct.pack('>I',len(x))+tag+x+struct.pack('>I',zlib.crc32(tag+x))
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+b[y*w*3:(y+1)*w*3]for y in range(h)),9))+chunk(b'IEND',b''))
def rgb(path):
 w,h,k,b=png(path);return w,h,bytearray(x for z in range(0,len(b),k)for x in b[z:z+3])
def overlay(name,i,temporal=False):
 path=D/'results'/name;rows=read_runtime(path)['rows'];r=rows[i];t=4
 if temporal:
  a={x['id']:x for x in rows[i-1]['records']};b={x['id']:x for x in r['records']}
  ids={k for k in a.keys()|b.keys()if k not in a or k not in b or a[k]['key']!=b[k]['key']}
  support=set().union(*(tiles(g[k]['r'],640,t)for k in ids for g in(a,b)if k in g))
  first=path/f'leaf-only-{i-1:03d}.png';second=path/f'leaf-only-{i:03d}.png'
 else:
  support=set(r['tiles']);first=path/f'direct-{i:03d}.png';second=path/f'selected-{i:03d}.png'
 w,h,a=rgb(first);_,_,b=rgb(second)
 for z in range(0,len(b),3):
  x=z//3%w;y=z//3//w
  diff=a[z:z+3]!=b[z:z+3];within=(x//t)+(y//t)*(w//t) in support
  if diff:b[z:z+3]=bytes((237,104,37))
  elif within:b[z:z+3]=bytes(int(.35*v+.65*c)for v,c in zip(b[z:z+3],(56,167,182)))
  else:b[z:z+3]=bytes(int(.35*v+.65*235)for v in b[z:z+3])
 write(D/'media'/f'{name}-{i:03d}-{"temporal" if temporal else "approx"}-support.png',w,h,b)
overlay('scale-48',4)
overlay('stress',4,True)
overlay('stress',8,True)
