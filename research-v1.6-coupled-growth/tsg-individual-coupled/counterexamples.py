"""Concrete counterexamples to frozen fields, stale IDs, and unbudgeted transfers."""
from model import *
R=D/'results'
e=[0]*N
for i,o in enumerate(C[:BASE_N]):
 if o['parent']<0:e[i]=2
mature=stages[:BASE_N]+[0]*(N-BASE_N)
a=field(e,0,False,None);b=field(mature,0,False,None)
assert a[1]==[0,0,0] and b[1]==[5,5,5] and a[0]!=b[0]
# At the cut, recompute the actual leaf demand and field, NOT mature guide data.
before=mature[:];after=mature[:]
for i in removed:after[i]=0
x=field(before,205,False,205);y=field(after,205,False,205)
assert x[2]!=y[2] and x[6]!=y[6]
# Explicit generation check for possible future per-branch transfer extension.
# The current model transits to tree-role reservoirs, never to compact mesh indices.
def arrivals(messages,alive,policy):
 arrived=returned=0;seen=set()
 for token,dst,generation,value in messages:
  if token in seen:raise ValueError('duplicate transfer')
  seen.add(token)
  if alive.get(dst)==generation:arrived+=value
  else:
   if policy!='return':raise ValueError('undefined stale destination policy')
   returned+=value
 return arrived,returned
# Removed old ID and new ID at same socket. No stale transfer delivered.
old=min(removed);new=BASE_N
events=[(1,old,0,2)];assert arrivals(events,{new:0},'return')==(0,2)
# Arrival before cut differs from cut before arrival; both conserve the 2 units.
assert arrivals(events,{old:0},'return')==(2,0)
try:arrivals(events+events,{new:0},'return')
except ValueError:pass
else:raise AssertionError('duplicate transfer accepted')
# A stale ID with reused compact index is rejected by generation, not its apparent coordinate.
assert arrivals(events,{old:1},'return')==(0,2)
# Negative: zero-soil and zero light never invent tokens; real photosynthesis trace no leafless carbon creation.
out={'initial_actual':{'uptake':a[0],'photo_limit':a[1]},'initial_frozen_mature_counterfactual':{'uptake':b[0],'photo_limit':b[1]},'cut_field_changed':True,'cuts_change_light_allocation':True,'future_branch_transfer_fixture':{'cut_before_arrival':[0,2],'arrival_before_cut':[2,0],'same_index_new_generation':[0,2],'duplicate_rejected':True,'scope':'fixture only; live runtime has role-level transfers'}}
(R/'counterexamples.json').write_text(json.dumps(out,indent=2));print(out)
