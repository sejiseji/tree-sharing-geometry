import json,random,statistics,collections
from pathlib import Path
a=json.load(open('results/field.json'));b=json.load(open('results/field-responsive.json'))
ids=range(3);cells={i:[] for i in ids}
for x,y,z,incoming,out,g in a['light']:
 for i,d,*_ in g:cells[i].extend([(x,y,z)]*(d//4))
rng=random.Random(277);counts=[]
for k in range(200):
 ds=collections.defaultdict(set)
 for i in ids:
  for c in rng.sample(cells[i],b['counts'][str(i)]['leaf_count']):ds[c].add(i)
 counts.append(sum(len(v)>1 for v in ds.values()))
print(json.dumps({'baseline_overlap':a['overlap']['multi_tree_leaf_cells'],'responsive_overlap':b['overlap']['multi_tree_leaf_cells'],'random_density_only_trials':200,'random_thinning_min':min(counts),'random_thinning_median':statistics.median(counts),'random_thinning_max':max(counts),'same_counts':[b['counts'][str(i)]['leaf_count'] for i in ids]},indent=2))
