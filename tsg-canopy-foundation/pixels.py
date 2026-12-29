import struct,zlib,math
from pathlib import Path
def read_png(p):
    b=Path(p).read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n'
    cur=8;compressed=b''
    while cur<len(b):
        n=struct.unpack_from('>I',b,cur)[0];tag=b[cur+4:cur+8];data=b[cur+8:cur+8+n];cur+=12+n
        if tag==b'IHDR':
            w,h,depth,typ,comp,filt,inter=struct.unpack('>IIBBBBB',data)
            assert depth==8 and typ in (2,6) and not inter
            channels=3 if typ==2 else 4
        if tag==b'IDAT':compressed+=data
    raw=zlib.decompress(compressed);stride=w*channels
    assert len(raw)==h*(stride+1)
    out=bytearray();prev=bytearray(stride);idx=0
    for _ in range(h):
        method=raw[idx];line=bytearray(raw[idx+1:idx+1+stride]);idx+=stride+1
        for i in range(stride):
            a=line[i-channels] if i>=channels else 0;b=prev[i];c=prev[i-channels] if i>=channels else 0
            if method==1:v=a
            elif method==2:v=b
            elif method==3:v=(a+b)//2
            elif method==4:
                p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
                v=a if pa<=pb and pa<=pc else b if pb<=pc else c
            elif method==0:v=0
            else:raise ValueError('filter')
            line[i]=(line[i]+v)&255
        out.extend(line);prev=line
    return (w,h,channels),out
def compare(a,b):
    shape,x=read_png(a);shape2,y=read_png(b);assert shape==shape2
    w,h,c=shape
    diffs=[abs(m-n) for m,n in zip(x,y)]
    pixels=sum(any(diffs[i:i+c]) for i in range(0,len(diffs),c))
    mse=sum(d*d for d in diffs)/len(diffs)
    psnr=float('inf') if mse==0 else 20*math.log10(255/math.sqrt(mse))
    return dict(pixels=pixels,total=w*h,mae=round(sum(diffs)/len(diffs),6),max=max(diffs),psnr=round(psnr,3))
if __name__=='__main__':
    for n in ('broad','open'):
        for v in ('front','reverse'):
            print(n,v,compare(Path(f'original-{n}/render/{v}.png'),Path(f'shared-{n}/render/{v}.png')))
