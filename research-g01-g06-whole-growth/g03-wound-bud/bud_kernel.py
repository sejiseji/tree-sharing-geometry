"""G03: distinct wound and bud occurrence, finite centimetre model."""
import kernel as k
from pathlib import Path
import json,math
D=Path(__file__).resolve().parent;OUT=D/'results'
def norm(v):return math.sqrt(k.dot(v,v))
def mul(v,a):return tuple(x*a for x in v)
def model():
    M=k.source_buds()
    tv=k.decode((D/'source/trunk.tsgo').read_bytes())[0]
    for name,m in M.items():
        assert m['host']==0
        rr=k.R[name];w=rr['wood_layout'];_,_,_,first,N,K=w[0];off=rr['channels']['trunk']['v0']+first
        rings=[tv[off+j*K:off+(j+1)*K] for j in range(N)];cs=[k.centroid(r) for r in rings]
        az=m['az'];axes=((math.cos(az),math.sin(az),0),(-math.sin(az),math.cos(az),0),(0,0,1))
        def local(p):return tuple(round(100*k.dot(a,k.sub(p,m['origin']))) for a in axes)
        def vector(p):return tuple(round(100*k.dot(a,p)) for a in axes)
        s=m['slot'];widx=max(range(K),key=lambda i:k.dot(k.sub(rings[s][i],cs[s]),axes[0]))
        wound=local(rings[s][widx]);occupied={row[1] for i,row in enumerate(w) if row[0]==0 and i not in m['states']['cut']['wood_removed']}
        buds=[]
        for j in range(max(1,s-2),min(N-1,s+3)):
            for a in (-2,0,2):
                i=(widx+a)%K;p=rings[j][i];n=vector(k.sub(p,cs[j]))
                buds.append(dict(id=m['wood_count']+len(buds),host=0,slot=j,vertex=i,world=p,p=local(p),normal=n,
                    live=j!=s and j not in occupied and k.d2(local(p),wound)>=12**2))
        m.update(wound=dict(host=0,slot=s,vertex=widx,p=wound,world=rings[s][widx],normal=vector(k.sub(rings[s][widx],cs[s])),closed=True),buds=buds,occupied=sorted(occupied))
        assert any(b['live'] for b in buds)
    return M
def weights(m,bank,points,light,target,intent):
    B=m['buds'];W=m['wound'];bins=k.spatial(points);rows=[]
    for b in B:
        p,n=b['p'],b['normal'];valid=b['live'] and b['slot']!=W['slot'] and b['slot'] not in m['occupied'] and k.d2(p,W['p'])>=144 and b['id']>=m['wood_count'] and b['host']==0
        for i,v in enumerate(bank):
            eligible=valid and k.dot(v,n)>0
            ps=sum(k.pressure(k.add(p,tuple(x*a//4 for x in v)),bins) for a in (1,2,3,4))
            # Same G02 direction score, with local occupancy sampled from each distinct bud.
            score=k.dot(v,light)//60-3*ps-intent*k.d2(k.add(p,v),target)//320
            rows.append([b['id'],i,eligible,ps,score,0])
    best=max((r[4] for r in rows if r[2]),default=0)
    for r in rows:r[5]=(1+max(0,210+r[4]-best)**2) if r[2] else 0
    return rows
def transformed(m,mat):
    q=dict(m);q['wound']=dict(m['wound'],p=k.act(mat,m['wound']['p']),normal=k.act(mat,m['wound']['normal']))
    q['buds']=[dict(b,p=k.act(mat,b['p']),normal=k.act(mat,b['normal'])) for b in m['buds']];return q
def main():
    M=model();fixtures=[];equiv=0;draws=0;negative=0
    for name,m in M.items():
        pts=m['states']['cut']['points']
        for label,goal in k.GOALS.items():
            for intent in (0,2):
                r=weights(m,k.BANK,pts,k.LIGHT,goal,intent);ws=[x[5] for x in r]
                assert sum(ws)>0
                samples=[k.draw(ws,i) for i in range(512)];draws+=len(samples)
                for a,t in samples:assert r[a][2] and t>=0
                f=dict(tree=name,goal=label,intent=intent,rows=r,samples=samples)
                fixtures.append(f)
                for mat in k.rotations():
                    q=transformed(m,mat)
                    r2=weights(q,[k.act(mat,v)for v in k.BANK],[k.act(mat,p)for p in pts],k.act(mat,k.LIGHT),k.act(mat,goal),intent)
                    assert r2==r;equiv+=len(r)
        # All three negative eligibility mechanisms tested with same chosen live bud.
        b=next(b for b in m['buds'] if b['live'])
        for bad in (dict(b,slot=m['wound']['slot']),dict(b,p=m['wound']['p']),dict(b,id=m['cut']),dict(b,host=999),dict(b,slot=m['occupied'][0])):
            q=dict(m,buds=[bad]);assert not any(r[5] for r in weights(q,k.BANK,pts,k.LIGHT,k.GOALS['wide'],2));negative+=48
    e,_=k.allocate(3,easy=True);z,_=k.allocate(3,zero=True);assert e==[8]*3 and z==[0]*3
    # No rejected candidate can receive water/stages. Allocation applies only after draw.
    summary=dict(trees=len(M),eligible_buds={n:sum(b['live'] for b in m['buds'])for n,m in M.items()},wound_slots={n:m['slot']for n,m in M.items()},fixtures=len(fixtures),candidate_rotation_checks=equiv,draws=draws,negative_candidate_checks=negative,easy_stages=e,zero_stages=z)
    (OUT/'source_buds.json').write_text(json.dumps(M,separators=(',',':')))
    (OUT/'bud_probabilities.json').write_text(json.dumps(fixtures,separators=(',',':')))
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2));print(summary)
if __name__=='__main__':main()
