"""Independent finite integer reference. Checks six scene outputs by direct face-key evaluation."""
from pathlib import Path
import struct, hashlib, json
p=Path("results")
leaf=[int(x,16).to_bytes(3,'big') for x in "245453 236053 2F6E52 3F8150 51954C 70A441 89B445 AABD48 BECC61 C9D45A".split()]
bark=[int(x,16).to_bytes(3,'big') for x in "674335 734D39 7E5843 603C32 885D43".split()]
autumn=[int(x,16).to_bytes(3,'big') for x in "72593A 8B5032 A85A35 B96B37 C27A39 D2993F E7AB43 DFA34F F1C35B F5CF69".split()]
capt=dict(line.split("=") for line in (p/"state.txt").read_text().splitlines());region=int(capt["patch"])
rawkeys=list(struct.iter_unpack("4B",(p/"facekeys.bin").read_bytes()))
classes=list(struct.iter_unpack("4B",(p/"keys.bin").read_bytes()))
ids=struct.iter_unpack("<H",(p/"faceclasses.bin").read_bytes())
assert all(classes[i[0]]==k for k,i in zip(rawkeys,ids))
def color(k,season,phase,local,shadow):
    isleaf,m,i,zone=k
    s=0 if not isleaf else max(0,min(255,season+int(season*local[i]/255)))
    orig=(leaf if isleaf else bark)[m]
    dst=autumn[m] if isleaf else orig
    tune=(12,3,-14) if phase==1 else (-14,-7,15) if phase==2 else (0,0,0)
    result=[]
    for a,b,d in zip(orig,dst,tune):
        pigment=(a*(255-s)+b*s+127)//255
        lit=min(255,max(0,pigment+d))
        result.append((lit*(255-shadow.get(zone,0))+127)//255)
    return bytes(result+[255])
loc=[70,-55,12]
scenarios=[("summer",0,0,loc,{}),("early",125,0,loc,{}),("late",245,0,loc,{}),("golden",125,1,loc,{}),("shade",125,0,loc,{region:65}),("individual",125,0,[70,55,12],{})]
for n,*s in scenarios:
    data=b"".join(color(k,*s) for k in rawkeys)
    assert data==(p/(n+"-direct.rgba")).read_bytes()
    assert b"".join(color(k,*s) for k in classes)==Path("game",n+".rgba").read_bytes()
    print(n,len(rawkeys),"exact direct/texture",hashlib.sha256(data).hexdigest()[:16])
# Verify fixed binary glTF against generation manifest and exact class lookup.
geom=json.loads((p/"geometry.json").read_text())
assert hashlib.sha256(Path("game/forest.glb").read_bytes()).hexdigest()==geom["glb_hash"]
for n,h in geom["inputs_sha256"].items():
    assert hashlib.sha256(Path("source",n).read_bytes()).hexdigest()==h
print("independent face comparisons",len(rawkeys)*len(scenarios),"and texture entries",len(classes)*len(scenarios))
