from pathlib import Path
import lzma,hashlib
D=Path(__file__).parent
for root in ('results','final','wide','short'):
 for x in sorted((D/root).glob('*/*/report.json')):
  p=x.with_suffix('.json.xz')
  if p.exists():continue
  raw=x.read_bytes();compressed=lzma.compress(raw,preset=4)
  p.write_bytes(compressed);assert lzma.decompress(compressed)==raw
  print(x.relative_to(D),len(raw),len(compressed),hashlib.sha256(raw).hexdigest(),flush=True)
