"""Connect the U06 environment decision to existing authored/base proxy compatibility.
Do not actually switch stale proxy meshes. Only inspect exact selected source-record compatibility."""
import collections,json,hashlib,sys
from pathlib import Path
src=Path(sys.argv[1]);environment=Path(sys.argv[2]);out=Path(sys.argv[3])
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def grp(ls):
 d=collections.defaultdict(list)
 for r in ls:d[str(r['group'])].append(r)
 return {k:sorted(v,key=lambda x:str(x['id'])) for k,v in d.items()}
fixture=json.loads((environment/'fixture.json').read_text());res=json.loads((environment/'results.json').read_text())
# Fixture may be a dictionary of species records.
assert set(res)=={'camphor','pine','ginkgo','cedar'}
summary={}
for s in res:
 f=fixture[s] if s in fixture else next(x for x in fixture if x['species']==s)
 assert f['species']==s
 allowed={str(x['id']):x['use_auth'] for x in f['records']}
 m=json.loads((src/s/'model.json').read_text());B=grp(m['base']);A=grp(m['authored'])
 H0={g:sha(v) for g,v in B.items()};H1={g:sha(v) for g,v in A.items()}
 Hmix={g:sha([y if allowed[str(x['id'])] else x for x,y in zip(B[g],A[g])]) for g in B}
 for g in B:
  assert [str(x['id']) for x in B[g]]==[str(x['id']) for x in A[g]]
 def state(scene):
  data=res[s][scene];place=res[s]['placements']['alone' if scene in ('alone','remove_neighbours') else 'forest']
  d={}
  for tree,group,mode in data['selected']:
   g=str(group);h=Hmix[g] if mode else H0[g]
   variant='Base' if h==H0[g] else ('Auth' if h==H1[g] else 'MixedRequiresRebuild')
   pose=place[str(tree)]
   key=sha([h,variant,pose,'wind-envelope-0.75'])
   # Existing CPU phase factor may be reused only when original group center and pose are frozen.
   # GPU CPFS's identity-basis guard rejects rotated instances.
   phase=sha([H0[g],pose,'CPFS source group','same frequency and clock basis'])
   d[(tree,g)]={'bound_key':key,'phase_input':phase,'variant':variant,'CPFS_GPU_pose_eligible':pose[2]==0}
  return d
 crowd=state('crowd')
 tests={}
 for scene in ['shade','remove_neighbours','prune']:
  nxt=state(scene);shared=set(crowd)&set(nxt)
  retained=sum(crowd[k]['bound_key']==nxt[k]['bound_key'] for k in shared)
  retained_phase=sum(crowd[k]['phase_input']==nxt[k]['phase_input'] for k in shared)
  tests[scene]={'previous_groups':len(crowd),'next_groups':len(nxt),'unchanged_bound_keys':retained,
                'invalidated_or_removed_bounds':len(crowd)-retained,'new_or_changed_bounds':len(nxt)-retained,
                'unchanged_phase_input_keys':retained_phase,'old_measured_whole_image_must_revalidate':True,
                'next_variant':dict(collections.Counter(z['variant'] for z in nxt.values())),
                'GPU_CPFS_rotated_instance_reject':sum(not z['CPFS_GPU_pose_eligible'] for z in nxt.values())}
  assert retained_phase==len(shared) # frozen source & same pose of surviving instances in this fixture
 summary[s]={'crowd_groups':len(crowd),'crowd_variants':dict(collections.Counter(z['variant'] for z in crowd.values())),'transitions':tests}
 print(s,summary[s],flush=True)
(out/'environment-integration.json').write_text(json.dumps({'input_fixture_sha256':hashlib.sha256((environment/'fixture.json').read_bytes()).hexdigest(),'input_results_sha256':hashlib.sha256((environment/'results.json').read_bytes()).hexdigest(),'gate':'exact source record match; existing bounds/material/render settings still must be checked, no proxy switched','species':summary},indent=2)+'\n')
