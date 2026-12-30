"""Create readable calibration reports for Godot native replay; never overwrite."""
import lzma
from pathlib import Path
for p in Path(__file__).parent.glob('*/*/calibration/report.json.xz'):
 q=p.with_suffix('')
 if not q.exists():q.write_bytes(lzma.decompress(p.read_bytes()))
 print(q)
