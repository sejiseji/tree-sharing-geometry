"""Original game pine mesh, black pine-inspired. Standard Python only."""
import random, math, json, hashlib, collections
from pathlib import Path
P=Path(__file__).parent
rng=random.Random(7051)
TAU=math.tau
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def length(a):return math.sqrt(dot(a,a))
def unit(a):return mul(a,1/max(length(a),1e-9))
def mix(a,b,t):return add(mul(a,1-t),mul(b,t))
def polar(a):return (math.cos(a),math.sin(a),0)
def point(x):return [round(v,5) for v in x]
def cubic(a,b,c,d,t):return add(add(mul(a,(1-t)**3),mul(b,3*(1-t)**2*t)),add(mul(c,3*(1-t)*t*t),mul(d,t**3)))
def spline(a,b,c,d,n):return [cubic(a,b,c,d,i/(n-1)) for i in range(n)]
def frame(axis):
    u=unit(cross(axis,(0,0,1) if abs(axis[2])<.92 else (1,0,0)));return u,unit(cross(axis,u))
wood={'vertices':[],'faces':[],'colors':[]}
def tube(path,r0,r1,sides):
    vs,fs,cs=wood['vertices'],wood['faces'],wood['colors'];off=len(vs);u0=None
    scale=[rng.uniform(.8,1.18)for j in range(sides)]
    for i,p in enumerate(path):
        t=i/(len(path)-1);axis=unit(sub(path[min(i+1,len(path)-1)],path[max(0,i-1)]))
        if u0 is None:u,v=frame(axis)
        else:
            u=unit(sub(u0,mul(axis,dot(u0,axis))));v=cross(axis,u)
        u0=u
        r=r1+(r0-r1)*(1-t)**1.1
        for j in range(sides):
            ang=TAU*j/sides
            q=add(p,mul(add(mul(u,math.cos(ang)),mul(v,math.sin(ang))),r*scale[j]))
            vs.append(point(q))
            light=(.88+.19*math.sin(j*3.41)+rng.uniform(-.07,.07))*(1+.12*t)
            base=(.087,.060,.039) if r>.08 else (.119,.085,.046)
            cs.append([round(x*light,5)for x in base]+[1.])
    for i in range(len(path)-1):
        for j in range(sides):
            fs.append([off+i*sides+j,off+i*sides+(j+1)%sides,off+(i+1)*sides+(j+1)%sides,off+(i+1)*sides+j])
    fs.append([off+j for j in reversed(range(sides))]);fs.append([off+(len(path)-1)*sides+j for j in range(sides)])
def trunk(z):
    return (.22*math.sin(z*.72)-.026*z,.12*math.sin(z*1.12)+.017*z,z)
tube([trunk(i*9.75/44)for i in range(45)],.40,.026,16)
# flared surface roots
for j in range(7):
    a=j*TAU/7+rng.uniform(-.18,.18);u=polar(a);q=mul(u,rng.uniform(.55,.95))
    tube(spline((0,0,.22),add(mul(u,.3),(0,0,.15)),add(mul(u,.6),(0,0,.06)),add(q,(0,0,-.01)),7),rng.uniform(.10,.17),.015,8)
base=[];authored=[];groups=[]
def needle_tuft(origin,axis):
    # 7 pairs, original geometry is physically narrow yet slightly thickened for raster sampling.
    vs=[];fs=[];u,v=frame(axis)
    for i in range(7):
        radial=add(mul(u,math.cos(TAU*i/7+rng.uniform(-.2,.2))),mul(v,math.sin(TAU*i/7+rng.uniform(-.2,.2))))
        for sign in (-1,1):
            start=add(origin,mul(axis,rng.uniform(-.022,.022)))
            n=unit(add(add(mul(radial,rng.uniform(.75,1.08)),mul(axis,rng.uniform(.45,.9))),mul(cross(radial,axis),sign*.12)))
            l=rng.uniform(.092,.14);side,other=frame(n)
            bend=add(start,add(mul(n,l*.55),mul(axis,l*.05)));tip=add(start,add(mul(n,l),mul(axis,l*.15)))
            idx=len(vs);w=rng.uniform(.0028,.0047)
            # three facets at base and bend, point tip; closed tape-like tapered needle.
            for p,r in ((start,w),(bend,w*.65)):
                for k in range(3):
                    a=TAU*k/3;vs.append(point(add(p,mul(add(mul(side,math.cos(a)),mul(other,math.sin(a))),r))))
            vs.append(point(tip))
            fs.extend([[idx,idx+2,idx+1],*[ [idx+k,idx+(k+1)%3,idx+3+(k+1)%3,idx+3+k]for k in range(3)],*[[idx+3+k,idx+3+(k+1)%3,idx+6]for k in range(3)]])
    green=rng.uniform(.84,1.20)
    return vs,fs,[round(x*green,5)for x in (.032,.109,.029)]+[1.]
def group(anchor,angle,zscale=1):
    g=len(groups);groups.append({'anchor':point(anchor),'angle':angle})
    # Seven branch-local twig paths spreading in flattened terminal canopy.
    for j in range(7):
        spread=(j-3)*.36 + rng.uniform(-.17,.17)
        a=angle+spread;u=polar(a);v=polar(a+math.pi/2)
        start=add(anchor,add(mul(v,rng.uniform(-.07,.07)),(0,0,rng.uniform(-.04,.04))))
        L=rng.uniform(.45,.95)*(1-.08*abs(j-3))
        h=rng.uniform(.08,.30)*zscale
        p1=add(start,add(mul(u,L*.33),(0,0,-.02)))
        p2=add(start,add(mul(u,L*.70),(0,0,h*.45)))
        end=add(start,add(mul(u,L),(0,0,h)))
        path=spline(start,p1,p2,end,9);tube(path,.014,.0024,5)
        # Attach tufts along distal twig, base nearly even, authored two dense bands.
        n=10
        for k in range(n):
            t=.22+.78*k/(n-1);is_tip=k==n-1
            ta=(.22+.16*k/4 if k<5 else .76+.24*(k-5)/4) if not is_tip else 1.
            p=cubic(start,p1,p2,end,t);pa=cubic(start,p1,p2,end,ta)
            axis=unit(sub(cubic(start,p1,p2,end,min(1,t+.02)),cubic(start,p1,p2,end,max(0,t-.02))))
            vs,fs,c=needle_tuft(p,axis);d=sub(pa,p)
            ident=len(base)
            rec={'id':ident,'group':g,'tip':is_tip,'verts':vs,'faces':fs,'color':c}
            base.append(rec)
            auth=dict(rec,verts=vs if is_tip else [point(add(x,d))for x in vs])
            authored.append(auth)
# main branches asymmetric in tier geometry; mature, exposed horizontal scaffolds
spec=[(2.9,.12,3.35),(3.27,3.08,3.42),(3.96,1.57,2.83),(4.25,4.65,3.10),(4.92,5.77,2.85),(5.41,2.15,2.75),(6.18,.65,2.4),(6.39,3.81,2.50),(7.16,5.00,2.02),(7.73,1.86,1.74),(8.47,3.28,1.40),(8.86,.40,1.12)]
for idx,(z,a,L) in enumerate(spec):
    ori=trunk(z);U=polar(a);V=polar(a+math.pi/2)
    wig=rng.uniform(-.55,.55);rise=rng.uniform(.12,.57)
    p1=add(ori,add(mul(U,L*.36),(0,0,L*.10)))
    p2=add(ori,add(add(mul(U,L*.70),mul(V,wig)),(0,0,-.12)))
    end=add(ori,add(add(mul(U,L),mul(V,wig*.48)),(0,0,rise)))
    r0=.15*(1-z/12)*rng.uniform(.8,1.18);tube(spline(ori,p1,p2,end,14),r0,.018,9)
    # progress along scaffold, alternate distinct sides; each secondary supports a single group
    n=6 if idx<8 else 4
    for j in range(n):
        t=.40+.56*j/(n-1);start=cubic(ori,p1,p2,end,t)
        ang=a+(-1 if j%2 else 1)*rng.uniform(.65,1.15)
        vec=polar(ang);l=rng.uniform(.55,1.04)*(1.08 if j<3 else .82)*(1.0 if idx<8 else .73)
        q1=add(start,add(mul(vec,l*.45),(0,0,.05)))
        q2=add(start,add(mul(vec,l*.78),(0,0,rng.uniform(.06,.22))))
        q3=add(start,add(mul(vec,l),(0,0,rng.uniform(.16,.34))))
        tube(spline(start,q1,q2,q3,8),.038*(1-.4*t),.006,7)
        group(q3,ang,1.0)
    group(end,a)
for j in range(4):
    a=j*TAU/4+.3;z=9.18+j*.12;ori=trunk(z);end=add(ori,add(mul(polar(a),.32),(0,0,.16)))
    tube([ori,mix(ori,end,.5),end],.032,.009,6);group(end,a,.9)
# Far LOD: one needle per pair, crossed thin tapering ribbons.
# Each uses actual needle axis and tip, not generic diamond/billboard.
def lod(vs):
    out=[];faces=[]
    for j in range(7):
        vv=vs[(2*j+j%2)*7:(2*j+j%2)*7+7]
        origin=tuple(sum(v[i]for v in vv[:3])/3 for i in range(3))
        tip=vv[6];axis=unit(sub(tip,origin));u,v=frame(axis);w=.007
        # Preserve actual axial envelope; crossed planar taper, thickness omitted.
        i=len(out);out += [point(add(origin,mul(u,w))),point(add(origin,mul(u,-w))),tip,point(add(origin,mul(v,w))),point(add(origin,mul(v,-w)))]
        faces += [[i,i+1,i+2],[i+3,i+4,i+2]]
    return out,faces
for b,c in zip(base,authored):
    for rec in (b,c):
        rec['lod_verts'],rec['lod_faces']=lod(rec['verts'])
        assert len(rec['lod_faces'])==14 and all(0 <= i < len(rec['lod_verts'])for f in rec['lod_faces']for i in f)
    if b['tip']:assert b['lod_verts']==c['lod_verts']
# end LOD
out={'species':'pine','wood':wood,'base':base,'authored':authored}
assert len(base)==len(authored)
for b,c in zip(base,authored):
    assert (b['id'],b['group'],b['tip'],b['color'],b['faces'],len(b['verts']))==(c['id'],c['group'],c['tip'],c['color'],c['faces'],len(c['verts']))
    if b['tip']: assert b['verts']==c['verts']
    D=sub(c['verts'][0],b['verts'][0])
    assert max(abs((y-x)-d)for p,q in zip(b['verts'],c['verts'])for x,y,d in zip(p,q,D))<.000021
(P/'model.json').write_text(json.dumps(out,separators=(',',':')))
print('groups',len(groups),'tufts',len(base),'tips',sum(x['tip']for x in base),'needle_mesh_vertices',sum(len(x['verts'])for x in base),'wood_vertices',len(wood['vertices']),'height',max(v[2] for x in base for v in x['verts']))
