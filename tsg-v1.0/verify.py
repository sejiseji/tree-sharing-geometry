"""Independent standard-library check of every exported integer section, growth ledger and cuts."""
import csv
from pathlib import Path
from collections import defaultdict
D=Path(__file__).resolve().parent/"game/generated"
def load(name):
    with (D/(name+".local")).open() as f:
        data={}
        for row in csv.DictReader(f):
            path=tuple(map(int,row['path'].split('/'))) if row['path'] else ()
            assert path not in data
            data[path]=(row['side'],tuple(int(row[k]) for k in ('dx','dy','dz')),int(row['yaw']),int(row['radius']),int(row['age']),int(row['children']))
        return data
def rotate(v,k):
    x,y,z=v
    for _ in range(k%4):x,z=-z,x
    return x,y,z
def flatten(data):
    result={};frames={};counts=defaultdict(int)
    for p in sorted(data):
        side,delta,yaw,radius,age,n=data[p]
        assert 0<=yaw<4 and radius>0 and age>=0 and n<=32
        if p:
            prev=p[:-1]
            assert prev in frames and p[-1]<data[prev][5]
            start,old_yaw=frames[prev]
            assert side in ('root','crown') and data[prev][0] in (side,'collar')
            assert radius<=data[prev][3] and delta!=(0,0,0)
            counts[prev]+=1
        else:
            assert side=='collar' and delta==(0,0,0)
            start,old_yaw=(0,0,0),0
        k=(old_yaw+yaw)%4
        end=tuple(a+b for a,b in zip(start,rotate(delta,k)))
        if side=='root':assert start[1]<=0 and end[1]<=0
        if side=='crown':assert start[1]>=0 and end[1]>=0
        frames[p]=(end,k)
        if p:result[p]=(side,start,end,radius,int(n==0))
    assert all(counts[p]==t[5] for p,t in data.items())
    return result
def check_csv(name,data):
    expected=flatten(data)
    with (D/(name+".csv")).open() as f:
        seen={}
        for row in csv.DictReader(f):
            p=tuple(map(int,row['path'].split('/')))
            assert p not in seen
            seen[p]=(row['side'],tuple(int(row[k]) for k in ('sx','sy','sz')),tuple(int(row[k]) for k in ('ex','ey','ez')),int(row['radius']),int(row['terminal']))
    assert seen==expected,(name,'mismatch')
    return len(seen)
def step(data):
    flat=flatten(data)
    roots=[];crown=[]
    for p, (side,_,end,_,terminal) in flat.items():
        if not terminal:continue
        signal=(8 if end[0]<0 else 5) if side=='root' else (4 if end[0]<0 else 8)
        demand=4 if signal>=4 else 2 if signal>0 else 0
        (roots if side=='root' else crown).append((p,signal,demand))
    offered=sum(s for _,s,_ in roots);remaining=offered
    out=dict(data);keys=set()
    for i in range(max(len(roots),len(crown))):
        for group in (roots,crown):
            if i>=len(group):continue
            p,signal,demand=group[i]
            budget=2*(min(remaining,demand)//2);remaining-=budget
            keys.add((data[p][:-1],budget,signal))
            if budget<2 or signal==0:continue
            side,delta,yaw,radius,age,_=data[p]
            n=1+(budget>=4);out[p]=(side,delta,yaw,radius,min(65535,age+1),n)
            for j in range(n):
                out[p+(j,)]=(side,(2 if signal>=4 else 1,(-2 if side=='root' else 2),0),1 if j==0 else 3,max(1,radius//2),0,0)
    return out,(offered,offered-remaining,remaining,len(roots)+len(crown),len(keys))
def prune(data,target):
    out={}
    parent=target[:-1];cut=target[-1]
    for p,v in data.items():
        if p[:len(target)]==target:continue
        if p==parent:v=(*v[:-1],v[-1]-1)
        if len(p)>len(parent) and p[:len(parent)]==parent and p[len(parent)]>cut:
            p=parent+(p[len(parent)]-1,)+p[len(parent)+1:]
        assert p not in out;out[p]=v
    return out
total=0
for name,target in [('cherry',(0,0,0)),('pine',(0,0)),('willow',(0,0,0))]:
    data=load(name);total+=check_csv(name,data)
    grown=data;rows=[]
    for _ in range(2):
        grown,ledger=step(grown);rows.append(ledger)
    assert grown==load(name+'-grown')
    with (D/(name+'-growth.ledger')).open() as f:
        actual=[tuple(int(row[k]) for k in ('offered','used','unused','requests','unique_rules')) for row in csv.DictReader(f)]
    assert actual==rows,(name,actual,rows)
    total+=check_csv(name+'-grown',grown)
    pruned=prune(prune(data,target),(1,0))
    assert pruned==load(name+'-pruned')
    total+=check_csv(name+'-pruned',pruned)
print(f"PASS: 9 full skeletons, {total} independently recomputed non-collar sections, 6 growth ledgers and 6 cuts")
