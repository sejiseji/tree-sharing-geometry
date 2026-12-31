"""Geometry inspection of graph-only bud ports; does not change G03 12 cm wound contract."""
import kernel as k,json
from pathlib import Path
D=Path(__file__).resolve().parent
tv=k.decode((D/'source/trunk.tsgo').read_bytes())[0]
bv=k.decode((D/'source/branch.tsgo').read_bytes())[0]
ports=0;passed=0;failed=0;cuts_with=0;min_positive=10000.
for name in k.NAMES:
    rr=k.R[name];w=rr['wood_layout']
    taken={}
    for p,s,*_ in w:
        if p>=0:taken.setdefault(p,set()).add(s)
    for p,s,_ in rr['leaf_layout']:taken.setdefault(p,set()).add(s)
    for i,r in enumerate(w):
        if 1<=i<9:continue
        par,slot,lev,p,N,K=r;off=rr['channels']['trunk' if i==0 else 'branch']['v0']+p-(0 if i==0 else w[9][3])
        v=tv if i==0 else bv;rs=[v[off+j*K:off+(j+1)*K] for j in range(N)]
        for j in range(1,N-1):
            wound=k.centroid(rs[j]);good=0
            for a in range(max(1,j-3),j):
                if a in taken.get(i,()):continue
                ports+=1
                dist=max(k.d2(p,wound)**.5 for p in rs[a])
                if dist>=.12:passed+=1;good+=1
                else:failed+=1
                if dist>0:min_positive=min(min_positive,dist)
            cuts_with+=bool(good)
assert ports==14721
r=dict(graph_ports=ports,has_vertex_at_least_12cm_from_cut_center=passed,none_at_least_12cm_from_cut_center=failed,cuts_with_at_least_one_passing_port=cuts_with,min_positive_max_vertex_distance_m=min_positive,scope="distance to cut-face centroid only; not physical clearance of entire wound face")
(D/'results/cut-clearance.json').write_text(json.dumps(r,indent=2));print(r)
