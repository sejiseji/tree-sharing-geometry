from nes import *
import random,json
rng=random.Random(2941)
cases=0;changed_cols=changed_soil=all_cols=all_soil=0
# Exact resource conservation plus order independence under arbitrary finite demands.
for supply in range(10):
 for a in range(10):
  for b in range(10):
   for c in range(5):
    d={5:a,2:b,8:c};v,rem=allocate(supply,d);rv,rrem=allocate(supply,dict(reversed(list(d.items()))))
    assert v==rv and rem==rrem
    assert sum(v.values())+rem==supply and all(0<=v[k]<=d[k] for k in d)
    if a==b:assert v[5]==v[2]
    cases+=1
for _ in range(400):
 leaf={};root={}
 for i in range(200):
  loc=(rng.randrange(16),rng.randrange(16),rng.randrange(8))
  leaf[loc]={j:rng.randrange(160) for j in range(3)}
  loc=(rng.randrange(12),rng.randrange(12),rng.randrange(-4,0))
  root[loc]={j:rng.randrange(50) for j in range(3)}
 old=direct(leaf,root)
 # Atomic snapshot updates, including removal, changed allocation, or added cell.
 nl={k:dict(v) for k,v in leaf.items()};nr={k:dict(v) for k,v in root.items()}
 for d in (nl,nr):
  c=rng.choice(list(d));d[c][rng.randrange(3)]+=5
  c=rng.choice(list(d));d.pop(c)
 result,cl,cs=incremental(leaf,root,nl,nr,old)
 assert result==direct(nl,nr)
 changed_cols+=cl;changed_soil+=cs;all_cols+=len(result[0]);all_soil+=len(result[1])
 for col,remain in result[0].values():assert sum(sum(v[1].values()) for v in col.values())+remain==LIGHT
 for c,(g,remain) in result[1].items():assert sum(g.values())+remain==soil_supply(c)
# Exact fractional symmetric grants can be impossible with indivisible integer tokens.
assert allocate(1,{0:1,1:1})[0]=={0:Q(1,2),1:Q(1,2)}
# Shared cell competition, disjoint cells (same total demand but different support), vertical light dependency
a=direct({(0,0,2):{0:400},(0,0,1):{1:800}}, {})
b=direct({(0,0,2):{0:400},(1,0,1):{1:800}}, {})
assert a[0][0,0][0][1][1][1]==600
assert b[0][1,0][0][1][1][1]==800
# Even if a lower cell itself has no edits, column predecessor changes its input.
assert direct({(0,0,2):{0:900},(0,0,1):{1:800}}, {})[0][0,0][0][1][1][1]==100
print(json.dumps(dict(allocation_cases=cases,snapshot_cases=400,changed_columns=changed_cols,total_columns=all_cols,changed_soil_cells=changed_soil,total_soil_cells=all_soil,negative_cases=['vertical downstream dependency','same demand distinct support','integer indivisible symmetry']),indent=2))
