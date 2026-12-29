import argparse,os,subprocess,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
def run(args):
    print("RUN", " ".join(args),flush=True)
    subprocess.run(args,check=True)
def hashes():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'game/generated').iterdir()) if p.suffix in ('.csv','.local','.ledger')}
p=argparse.ArgumentParser();p.add_argument('--render',action='store_true');args=p.parse_args()
run(['cargo','test','--offline'])
run(['cargo','test','--release','--offline'])
run(['lean','lean/TSG.lean'])
(root/'game/generated').mkdir(parents=True,exist_ok=True)
run(['cargo','run','--release','--offline','--bin','export'])
first=hashes()
run([sys.executable,'verify.py'])
run(['cargo','run','--release','--offline','--bin','export'])
assert hashes()==first
assert len(first)==21, len(first)
print("PASS 21 deterministic data files")
if args.render:
    (root/'game/captures').mkdir(parents=True,exist_ok=True)
    godot=os.environ.get('GODOT','godot')
    run([godot,'--headless','--path','game','--script','res://Lab.gd','--check-only'])
    command=[godot,'--path','game','--quit-after','600','--','--capture']
    result=subprocess.run(command,check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=120)
    print(result.stdout)
    assert 'CAPTURE PASS 12' in result.stdout
    assert 'SCRIPT ERROR' not in result.stdout and '\nERROR:' not in result.stdout
    assert len(list((root/'game/captures').glob('*.png')))==12
print("ALL PASS")
