"""Reproduce Godot captures without changing original game/project or input data."""
from pathlib import Path
import shutil,sys,subprocess,json,os,argparse
ap=argparse.ArgumentParser();ap.add_argument("--assets",type=Path,required=True);ap.add_argument("--work",type=Path,required=True);a=ap.parse_args();BASE=a.assets.expanduser().resolve();P=a.work.expanduser().resolve();P.mkdir(parents=True,exist_ok=False);GAME=P/'render-game';DATA=P/'render-data'
GAME.mkdir(exist_ok=True);DATA.mkdir(exist_ok=True)
for p in (BASE/'game').iterdir():
 if p.is_file() and p.suffix in ('.gd','.gdshader','.tscn','.godot'):shutil.copy2(p,GAME/p.name)
g=GAME/'PatchLab.gd'
s=g.read_text().split('func run():')[0]
s+='''func run():
 for i in range(16):
  trees[i].node.visible=i==0;trees[i].node.position=Vector3.ZERO
 var folder=results.path_join("motion");DirAccess.make_dir_recursive_absolute(folder)
 camera(27.,.28,-.06)
 for i in range(120):
  set_time(i/20.)
  for n in ["FullAuth","FarAuth","MixedAuth","PatchAuth"]:
   mode(n);await warm(1)
   assert(get_viewport().get_texture().get_image().save_png(folder.path_join("%s_%04d.png"%[n,i]))==OK)
 print("PASS extended capture ",species," 120x4")
 get_tree().quit()
'''
g.write_text(s)
godot=shutil.which(os.environ.get("GODOT","godot"));assert godot,"Set GODOT to installed executable"
for sp in ('camphor','pine','ginkgo','cedar'):
 dst=DATA/sp;dst.mkdir(exist_ok=True)
 for n in ('catalog.glb','patch.glb','atlas-Auth.png','atlas-Base.png','build.json'):
  p=dst/n
  if not p.exists():p.symlink_to(BASE/sp/n)
 with (P/(sp+'-capture.log')).open('w') as out:
  subprocess.run([str(godot),'--path',str(GAME),'res://PatchLab.tscn','--rendering-method','mobile','--disable-vsync','--resolution','720x720','--',str(DATA),sp],stdout=out,stderr=subprocess.STDOUT,check=True)
 folder=dst/'patch-native/motion'
 assert all((folder/f'{mode}_{i:04d}.png').is_file() for i in range(120) for mode in ('FullAuth','FarAuth','MixedAuth','PatchAuth'))
 print('CAPTURE PASS',sp,flush=True)
