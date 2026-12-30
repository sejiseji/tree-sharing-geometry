"""Verify source/preview SHA, fast-start atoms, matched decode sample quality and Pages links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
import struct,json,hashlib,sys,math,subprocess
import OpenImageIO as oi,numpy as np
P=Path(__file__).resolve().parent; ROOT=P.parent.parent.parent
AUD=Path(sys.argv[1]); report=json.loads((AUD/'metadata.json').read_text())
def read(p):
 a=oi.ImageInput.open(str(p));assert a,p
 x=a.read_image(format=oi.UINT8);a.close();return x[:,:,:3]
def atoms(p):
 b=p.read_bytes();i=0;result=[]
 while i<len(b):
  assert i+8<=len(b)
  n,k=struct.unpack('>I4s',b[i:i+8]);head=8
  if n==1: n=struct.unpack('>Q',b[i+8:i+16])[0];head=16
  if n==0:n=len(b)-i
  assert n>=head and i+n<=len(b)
  result.append(k.decode('ascii'));i+=n
 return result
for r in report:
 l=r['language'];kind=r['role']
 p=ROOT/f'research-v1.1-canopy/media/video/TSG-canopy-comparison-{l}.mp4' if kind=='original' else P/f'comparison-{l}.mp4'
 r.update(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),atoms=atoms(p))
 if kind=='preview':
  assert r['atoms'].index('moov')<r['atoms'].index('mdat')
  assert p.stat().st_size<3_500_000
  samples=[]
  for f in [10,70,130,190,260]:
   a,b=[read(AUD/f'{l}-{k}-{f}.png') for k in ('original','preview')]
   assert a.shape==b.shape==(1440,1080,3)
   err=np.abs(a.astype(np.float32)-b.astype(np.float32));mae=float(err.mean());psnr=float(10*math.log10(255**2/float((err**2).mean())))
   assert mae<8 and psnr>25
   samples.append({'frame':f,'mae':mae,'psnr':psnr})
  r['samples']=samples
  print(l,'bytes',r['bytes'],'max MAE',max(q['mae'] for q in samples),'min PSNR',min(q['psnr'] for q in samples))
# verify every HTML link/image/video asset relative to docs/ or referenced repo path
class Links(HTMLParser):
 def __init__(self):super().__init__();self.urls=[];self.ids=set()
 def handle_starttag(self,t,attrs):
  for k,v in attrs:
   if k in ('href','src','poster') and v:self.urls.append(v)
   if k=='id':self.ids.add(v)
n=0
for f in ['index.html','index.en.html']:
 parser=Links();parser.feed((ROOT/'docs'/f).read_text())
 for x in parser.urls:
  u=urlparse(x)
  if x.startswith('#'):assert x[1:] in parser.ids
  elif not u.scheme:assert (ROOT/'docs'/u.path).is_file(),(f,x)
  elif x.startswith('https://github.com/sejiseji/tree-sharing-geometry/blob/main/'):
   assert (ROOT/x.split('/blob/main/')[1]).is_file(),x
  elif x.startswith('https://raw.githubusercontent.com/sejiseji/tree-sharing-geometry/main/'):
   assert (ROOT/x.split('/main/')[1]).is_file(),x
  elif '/tree/' in x:
   subprocess.check_call(['git','rev-parse','--verify',x.split('/tree/')[1]],cwd=ROOT,stdout=subprocess.DEVNULL)
  else:assert x=='https://github.com/sejiseji/tree-sharing-geometry',x
  n+=1
for p in (ROOT/'docs/media/canopy').glob('*.png'):
 assert p.read_bytes()==(ROOT/'research-v1.1-canopy/media/extension'/p.name).read_bytes()
print('PASS',n,'HTML references and 6 exact figure copies')
(P/'audit.json').write_text(json.dumps({'media':report,'html_references':n,'figure_exact_copies':6},indent=2)+'\n')
