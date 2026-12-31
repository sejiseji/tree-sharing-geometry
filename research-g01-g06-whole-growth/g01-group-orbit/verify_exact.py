"""Independent necessary-invariant audit: pairwise first triangle distances.
If no duplicates in each semantic role with vertex count, no ordered rigid
congruence can exist (even with reflections). Python Fraction directly from f32.
"""
from fractions import Fraction
from pathlib import Path
import sys,json,collections
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/"source"))
from organ_codec import decode
r=json.loads((D/"source/registry.json").read_text())
out={}
for role in ("trunk","branch","leaf","root_flare","root_underground"):
    v,*_=decode((D/"source"/(role+".tsgo")).read_bytes());seen=set();duplicates=0;n=0;triangles=0
    for name in ("broad","open","lean"):
        rr=r[name];o=rr["channels"][role]["v0"]
        if role=="leaf":spans=[(p,15) for _,_,p in rr["leaf_layout"]]
        elif role=="root_underground":spans=[(x["first"],x["rings"]*x["sides"])for x in rr["root_layout"]]
        else:
            w=rr["wood_layout"][:1] if role=="trunk" else rr["wood_layout"][1:9] if role=="root_flare" else rr["wood_layout"][9:]
            spans=[(p-w[0][3],N*K) for _,_,_,p,N,K in w]
        for p,nv in spans:
            a,b,c=[[Fraction(x) for x in z] for z in v[o+p:o+p+3]]
            def d(x,y):return sum((i-j)**2 for i,j in zip(x,y))
            A,B,C=d(a,b),d(a,c),d(b,c)
            # Four times Gram determinant: first ordered triangle has positive area.
            if 4*A*B-(A+B-C)**2>0:triangles+=1
            key=(nv,A,B,C)
            duplicates+=key in seen;seen.add(key);n+=1
    out[role]={"organs":n,"duplicate_necessary_keys":duplicates,"noncollinear_first_triangles":triangles}
    print(role,out[role],flush=True)
assert all(v["duplicate_necessary_keys"]==0 for v in out.values())
(D/"results/independent-exact.json").write_text(json.dumps(out,indent=2))
print("Independent Fraction audit: no repeated necessary invariants; exact ordered rotation representatives all distinct.")
