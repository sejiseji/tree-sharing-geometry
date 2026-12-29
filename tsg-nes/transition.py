"""Immutable snapshot, pure proposed demand, shared settlement, atomic commit."""
from nes import allocate,Q
from collections import defaultdict
import random,json
def tick(tips,stock,shared):
 # tip state = cell, age, capacity, prior reserve, effective light. Ages/capacities integer.
 proposed={};memo={};evaluations=0
 for i,(c,age,cap,reserve,light) in tips.items():
  key=age,cap,light
  if shared and key in memo:demand=memo[key]
  else:
   demand=min(cap,1+age//2+light//3);evaluations+=1;memo[key]=demand
  proposed[i]=(c,demand)
 claims=defaultdict(dict)
 for i,(c,d) in proposed.items():claims[c][i]=d
 remaining=dict(stock);grants={}
 for c,people in claims.items():
  if c not in stock:raise ValueError("unregistered soil cell")
  allocated,left=allocate(stock[c],people);grants.update(allocated);remaining[c]=left
 # The grant is never reused from the proposal memo.
 next_tips={i:(c,age+1,cap,reserve+grants[i],light) for i,(c,age,cap,reserve,light) in tips.items()}
 assert sum(stock.values())==sum(remaining.values())+sum(grants.values())
 return next_tips,remaining,grants,evaluations
# Equivalent requests, one common unit, exact fractional grants. Removing one changes other grant.
tips={0:((0,0,0),0,1,Q(0),0),1:((0,0,0),0,1,Q(0),0),2:((1,0,0),0,1,Q(0),0)}
stock={(0,0,0):1,(1,0,0):1}
a=tick(tips,stock,True);b=tick(dict(reversed(list(tips.items()))),stock,True)
assert a[:3]==b[:3] and a[2]=={0:Q(1,2),1:Q(1,2),2:Q(1)}
c=tick({i:t for i,t in tips.items() if i!=0},stock,True)
assert c[2][1]==1 and c[2][2]==a[2][2]
# Empty column cells were dependencies; new blocker or move across columns affects downstream.
from nes import direct,incremental
base={(0,0,0):{0:400},(1,0,0):{1:400}}
block={(0,0,2):{2:1000},**base}
move={(1,0,2):{2:1000},**base}
x=direct(base,{});y,n,_=incremental(base,{},block,{},x)
assert n==1 and y==direct(block,{}) and y[0][0,0][0][0][1][0]==0
z,n,_=incremental(block,{},move,{},y)
assert n==2 and z==direct(move,{}) and z[0][0,0][0][0][1][0]==400 and z[0][1,0][0][0][1][1]==0
rng=random.Random(533);ex=0;sh=0;count=0
for _ in range(100):
 stock={(i,0,0):rng.randrange(30,160) for i in range(8)}
 a={i:((rng.randrange(8),0,0),rng.randrange(4),rng.randrange(1,5),Q(0),rng.randrange(6)) for i in range(64)};b=dict(a);sa=dict(stock);sb=dict(stock)
 for t in range(8):
  da=tick(a,sa,False);db=tick(b,sb,True)
  assert da[:3]==db[:3];a,sa=da[:2];b,sb=db[:2];ex+=da[3];sh+=db[3];count+=1
print(json.dumps({'ticks':count,'direct_proposal_evaluations':ex,'shared_proposal_evaluations':sh,'root_reallocation_test':True,'empty_light_cell_move_test':True}))
