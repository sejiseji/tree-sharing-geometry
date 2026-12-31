"""Pruning-conditioned stochastic growth: finite, integer centimetre local frame.
Geometry proposal bank is reused; probability selection, eligibility, and resources
are per occurrence. No biological calibration and no observation proxy is used.
"""
from pathlib import Path
import sys,json,math,itertools,collections,hashlib,statistics
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/"source"))
from organ_codec import decode
R=json.loads((D/"source/registry.json").read_text())
NAMES=("broad","open","lean")
ROLES=("trunk","branch","root_flare","root_underground","leaf")
OUT=D/"results";OUT.mkdir(exist_ok=True)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def d2(a,b):return dot(sub(a,b),sub(a,b))
def centroid(v):return tuple(sum(p[i] for p in v)/len(v) for i in range(3))
def descendants(w,cut):
    out={cut}
    for i,r in enumerate(w):
        if r[0] in out:out.add(i)
    # Different algorithm, parent-chain independent check.
    def removed(i):
        while i>=0:
            if i==cut:return True
            i=w[i][0]
        return False
    assert out=={i for i in range(len(w)) if removed(i)}
    return out
def template_bank():
    # U05's 16 azimuths x three profiles. Offsets are cm and divisible by 4;
    # fixed local, shareable regardless of individual. Three shapes include rise.
    result=[]
    for i in range(16):
        a=math.tau*i/16
        for run,rise in ((300,60),(240,140),(140,260)):
            v=(round(run*math.cos(a)/4)*4,round(run*math.sin(a)/4)*4,round(rise/4)*4)
            result.append(v)
    return result
BANK=template_bank()
GOALS={"wide":(300,0,60),"upright":(140,0,260)}
LIGHT=(12,-7,40)
def spatial(points,width=50):
    bins=collections.defaultdict(list)
    for p in points:bins[tuple(x//width for x in p)].append(p)
    return bins
def pressure(p,bins,r=50):
    key=tuple(x//50 for x in p);rad=r*r
    return sum(d2(p,x)<=rad for d in itertools.product((-1,0,1),repeat=3) for x in bins.get(add(key,d),()))
def score_kernel(bank,points,light,target,intent,eligible=True):
    # Only the circular metric is used for density; grid indexing is an exact acceleration.
    bins=spatial(points)
    pressures=[];scores=[]
    for v in bank:
        ps=sum(pressure(tuple(x*k//4 for x in v),bins) for k in (1,2,3,4))
        pressures.append(ps)
        # Integer scores are negative occupancy, positive light, and optional intent.
        # The target is a designer preference, not botanical force.
        scores.append(dot(v,light)//60-3*ps-intent*d2(v,target)//320)
    m=max(scores); weights=[1+max(0,210+s-m)**2 if eligible else 0 for s in scores]
    return pressures,scores,weights
MASK=(1<<64)-1
def splitmix(s):
    s=(s+0x9E3779B97F4A7C15)&MASK
    z=s
    z=((z^(z>>30))*0xBF58476D1CE4E5B9)&MASK
    z=((z^(z>>27))*0x94D049BB133111EB)&MASK
    return s,z^(z>>31)
def draw(weights,seed):
    total=sum(weights)
    if total==0:return -1,-1
    # Rejection eliminates modulo bias for integer categorical weights.
    lim=(1<<64)-((1<<64)%total);s=seed&MASK
    while True:
        s,u=splitmix(s)
        if u<lim:break
    t=u%total
    c=0
    for i,w in enumerate(weights):
        c+=w
        if t<c:return i,t
    raise AssertionError("coverage")
def matrix_det(m):return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0])
def act(m,v):return tuple(dot(a,v) for a in m)
def rotations():
    for perm in itertools.permutations(range(3)):
        for sign in itertools.product((-1,1),repeat=3):
            m=tuple(tuple(sign[i] if j==perm[i] else 0 for j in range(3))for i in range(3))
            if matrix_det(m)==1:yield m
def source_buds():
    b,_,_,_,_=decode((D/"source/branch.tsgo").read_bytes())
    t,_,_,_,_=decode((D/"source/trunk.tsgo").read_bytes())
    l,_,_,_,_=decode((D/"source/leaf.tsgo").read_bytes())
    result={}
    for name in NAMES:
        rr=R[name];w=rr["wood_layout"];span=rr["channels"]["branch"];base=span["v0"]-w[9][3]
        def centers(i):
            par,slot,level,f,N,K=w[i]
            vv=t if i==0 else b
            off=rr["channels"]["trunk"]["v0"]+f if i==0 else base+f
            return [centroid(vv[off+j*K:off+(j+1)*K]) for j in range(N)]
        prim=[i for i,r in enumerate(w) if r[2]==1]
        cut=max(prim,key=lambda i:d2(centers(i)[0][:2],centers(i)[-1][:2]))
        host,slot=w[cut][:2];origin=centers(host)[slot];v=sub(centers(cut)[-1],origin);az=math.atan2(v[1],v[0])
        axes=((math.cos(az),math.sin(az),0),(-math.sin(az),math.cos(az),0),(0,0,1))
        def local(p):return tuple(round(100*dot(a,sub(p,origin))) for a in axes)
        # Nearby sibling, cut for comparison under the same remaining socket.
        sibling=min((i for i in prim if i!=cut),key=lambda i:d2(centers(i)[0],origin))
        removed=descendants(w,cut); sibling_removed=descendants(w,sibling)
        sets={}
        off=rr["channels"]["leaf"]["v0"]
        leafrows=[(i,par,local(centroid(l[off+p:off+p+15])))for i,(par,slot,p) in enumerate(rr["leaf_layout"])]
        for label,dead in (("cut",removed),("two_cuts",removed|sibling_removed),("uncut",set())):
            gone=[i for i,par,p in leafrows if par in dead]
            points=[p for i,par,p in leafrows if par not in dead and d2(p,(0,0,0))<=420**2]
            sets[label]={"wood_removed":sorted(dead),"leaves_removed":gone,"points":points}
        result[name]={"cut":cut,"sibling":sibling,"host":host,"slot":slot,"origin":origin,"az":az,
            "states":sets,"wood_count":len(w),"leaf_count":len(leafrows)}
    return result
def allocate(n=3,drought=False,zero=False,cut=True,easy=False):
    # Individual stage cap 8. Shared water/carbon inventory belongs to garden, not the cached shape.
    stages=[0]*n;water=carbon=0;ledger=[];income=[0,0];spent=[0,0]
    for tick in range(16):
        iw,ic=(0,0) if zero or (drought and tick<4) else (n,2*n) if easy else (2,4)
        water+=iw;carbon+=ic;income[0]+=iw;income[1]+=ic
        for k in range(n):
            i=(tick+k)%n;old=stages[i];granted=bool(cut and old<8 and water>=1 and carbon>=2)
            if granted:water-=1;carbon-=2;stages[i]+=1;spent[0]+=1;spent[1]+=2
            ledger.append([tick,i,iw,ic,old,stages[i],water,carbon,int(granted)])
            iw=ic=0
    assert water==income[0]-spent[0] and carbon==income[1]-spent[1]
    return stages,ledger
def main():
    models=source_buds()
    (OUT/"source_buds.json").write_text(json.dumps(models,separators=(",",":")))
    (OUT/"bank.json").write_text(json.dumps(BANK))
    rows=[(i*3+j,*p) for i,n in enumerate(NAMES) for j,s in enumerate(("cut","two_cuts","uncut")) for p in models[n]["states"][s]["points"]]
    (OUT/"points.tsv").write_text("\n".join("\t".join(map(str,x)) for x in rows)+"\n")
    for n in (1,3,12,48):
        stages,ledger=allocate(n,easy=True)
        assert stages==[8]*n and all(next(r[0] for r in ledger if r[1]==i and r[5]==8)==7 for i in range(n))

    summary={};fixtures=[];samples=[];equiv=0;proposals=0;cache={}
    for name,m in models.items():
        for state in ("cut","two_cuts","uncut"):
            pts=m["states"][state]["points"];eligible=state!="uncut"
            for goal,target in GOALS.items():
                for intent in (0,2):
                    pressures,scores,weights=score_kernel(BANK,pts,LIGHT,target,intent,eligible)
                    # Candidate-wise equality certificate, not sample reuse.
                    key=(tuple(range(48)),tuple(scores),eligible,210)
                    old=cache.setdefault(key,tuple(weights));assert old==tuple(weights)
                    result=[draw(weights,seed)[0] for seed in range(512)]
                    for seed,idx in enumerate(result):samples.append((len(fixtures),seed,*draw(weights,seed)))
                    f={"name":name,"state":state,"goal":goal,"intent":intent,"target":target,"light":LIGHT,"eligible":eligible,
                       "pressure":pressures,"scores":scores,"weights":weights}
                    fixtures.append(f);proposals+=48
                    if eligible:
                        # Exact weighted goal risk and empirical distribution. Both describe a finite model.
                        ds=[d2(v,target) for v in BANK];total=sum(weights)
                        near=sum(w for w,e in zip(weights,ds) if e<=100**2)/total
                        mean=sum(w*e for w,e in zip(weights,ds))/total
                        counts=collections.Counter(result)
                        f.update({"total":total,"expected_squared_error_cm2":mean,"prob_within_1m":near,"sample_distinct":len(counts),"hist":dict(counts)})
                    else:f.update({"total":0,"no_growth":1})
                    # Full group transport: points and sample offsets all transformed.
                    for mat in rotations():
                        b2=[act(mat,v) for v in BANK];p2=[act(mat,p) for p in pts]
                        a,b,c=score_kernel(b2,p2,act(mat,LIGHT),act(mat,target),intent,eligible)
                        assert (a,b,c)==(pressures,scores,weights)
                        assert draw(c,17)==draw(weights,17)
                        equiv+=48
                    print(name,state,goal,intent,str(f.get("prob_within_1m","no growth")),flush=True)
    # Fixed-world asymmetry control: rotate geometry and intent but hold east light.
    m=((-1,0,0),(0,-1,0),(0,0,1));light=(300,0,0)
    bi=[act(m,v) for v in BANK];p0,s0,w0=score_kernel(BANK,[],light,(0,0,0),0)
    _,_,fixed=score_kernel(bi,[],light,(0,0,0),0)
    _,_,co=score_kernel(bi,[],act(m,light),(0,0,0),0)
    assert fixed!=w0 and co==w0
    # Distinct seed vs same seed; no resource or no live bud means no growth.
    for label,zero,dry,cut in (("garden",False,False,True),("drought",False,True,True),("zero",True,False,True),("uncut",False,False,False),("easy",False,False,True)):
        stages,ledger=allocate(3,dry,zero,cut,label=="easy");summary[label]={"stages":stages,"ledger":ledger}
    assert summary["zero"]["stages"]==[0,0,0] and summary["uncut"]["stages"]==[0,0,0]
    summary.update({"fixtures":len(fixtures),"candidate_scores":proposals,"equivariance_candidate_checks":equiv,
                    "samples":len(samples),"cache_classes":len(cache),"fixed_world_negative":True})
    (OUT/"probabilities.json").write_text(json.dumps(fixtures,indent=2))
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2))
    # Plain TSV for independent Rust: all scores reconstructed from immutable candidate + pressure.
    def flat(v):return [str(x) for x in v]
    rows=[]
    for j,f in enumerate(fixtures):
        for i,v in enumerate(BANK):
            rows.append([j,i,*v,*f["light"],*f["target"],f["intent"],int(f["eligible"]),f["pressure"][i],f["scores"][i],f["weights"][i]])
    (OUT/"scores.tsv").write_text("\n".join("\t".join(map(str,r))for r in rows)+"\n")
    (OUT/"samples.tsv").write_text("\n".join("\t".join(map(str,r))for r in samples)+"\n")
    (OUT/"ledger.tsv").write_text("\n".join("\t".join(map(str,[k,*r]))for k,label in enumerate(("garden","drought","zero","uncut","easy"))for r in summary[label]["ledger"])+"\n")
    print("PASS", {k:v for k,v in summary.items() if k not in ("garden","drought","zero","uncut","easy")})
if __name__=="__main__":main()
