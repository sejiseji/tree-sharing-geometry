"""General ring-index cuts: finite graph, exact retained source rings; no root cuts."""
import kernel as k
import json
from pathlib import Path
D=Path(__file__).resolve().parent
def cut_at(name,organ,ring):
    rr=k.R[name];w=rr['wood_layout'];L=rr['leaf_layout']
    if not (0<=organ<len(w) and (organ==0 or organ>=9) and 1<=ring<w[organ][4]-1):
        raise ValueError("Only interior sampled stem/branch rings")
    removed=set();retained_rings={}
    for i,r in enumerate(w):
        par,slot,level,off,N,K=r
        if par in removed or (par==organ and slot>=ring):removed.add(i)
        else:retained_rings[i]=ring+1 if i==organ else N
    gone={i for i,(p,s,_) in enumerate(L) if p in removed or (p==organ and s>=ring)}
    # Fresh bud ports are earlier than cut; no shared slot with existing children/leaves.
    occupied={v[1] for i,v in enumerate(w) if i not in removed and v[0]==organ}
    occupied|={s for i,(p,s,_) in enumerate(L) if i not in gone and p==organ}
    ports=[j for j in range(max(1,ring-3),ring) if j not in occupied]
    buds=[dict(host=organ,slot=j,id=len(w)+a)for a,j in enumerate(ports)]
    assert all(b['slot']<ring and b['id']>=len(w) and b['host']==organ for b in buds)
    return dict(tree=name,organ=organ,ring=ring,removed=sorted(removed),leaf_removed=sorted(gone),
                retained_rings=retained_rings,wound={"host":organ,"ring":ring,"closed":True},buds=buds)
def independent(name,organ,ring):
    rr=k.R[name];w=rr['wood_layout'];L=rr['leaf_layout']
    def lost(i):
        while i!=0:
            p,s,*_=w[i]
            if p==organ:return s>=ring
            i=p
        return False
    dead=[i for i in range(len(w)) if lost(i)]
    return dead,[i for i,(p,s,_) in enumerate(L) if lost(p) or (p==organ and s>=ring)]
def main():
    samples=[];cuts=0;occ=0;empty=0
    for name in k.NAMES:
        w=k.R[name]['wood_layout']
        for i,row in enumerate(w):
            if 1<=i<9:continue
            for j in range(1,row[4]-1):
                r=cut_at(name,i,j);a,b=independent(name,i,j)
                assert (r['removed'],r['leaf_removed'])==(a,b)
                assert r['retained_rings'][i]==j+1 and i not in a
                assert all(v['slot']<j for v in r['buds'])
                cuts+=1;occ+=len(r['buds']);empty+=not r['buds']
                if len(samples)<1 or (i==0 and j==row[4]//2) or (i in (9,10) and j==row[4]//2):
                    samples.append({k:v for k,v in r.items() if k!='retained_rings'})
    for name in k.NAMES:
        for i,j in ((1,2),(0,0),(0,99),(-1,2)):
            try:cut_at(name,i,j)
            except ValueError:pass
            else:raise AssertionError("invalid accepted")
    s=dict(valid_cuts=cuts,eligible_occurrences=occ,without_bud=empty,negative_input=12,examples=samples)
    (D/'results/cut_graph.json').write_text(json.dumps(s,separators=(',',':')))
    print({k:v for k,v in s.items() if k!='examples'})
if __name__=='__main__':main()
