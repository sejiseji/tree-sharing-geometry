"""Independent sample of actual leaf centroids and terminal root organs in saved Blender meshes."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base))
from nes import *
mode=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'baseline'
specs=json.loads((base/'specimens.json').read_text());leafpoints={};rootpoints={};counts={}
bpy.ops.wm.read_factory_settings(use_empty=True)
for s in specs:
 i=s['id'];origin=V(s['origin'])
 with bpy.data.libraries.load(str(base/'results'/f'{mode}-{i}'/'shared.blend'),link=False) as (source,dst):
  dst.objects=list(source.objects)
 leaf=next(o for o in dst.objects if o.get('role')=='leaves');root=next(o for o in dst.objects if o.get('role')=='root');wood=next(o for o in dst.objects if o.get('role')=='wood')
 l=json.loads(leaf['layout']);rr=json.loads(root['layout'])
 leafpoints[i]=[tuple(sum((leaf.data.vertices[start+j].co for j in range(15)),V())/15+origin) for _,_,start in l]
 parents={r['parent'] for r in rr if r['parent']>=0};rootpoints[i]=[tuple(sum((root.data.vertices[r['first']+(r['rings']-1)*r['sides']+j].co for j in range(r['sides'])),V())/r['sides']+origin) for r in rr if r['id'] not in parents]
 counts[str(i)]={'leaf_count':len(l),'root_terminals':len(rootpoints[i]),'root_organs':len(rr),'wood_sections':len(json.loads(wood['layout']))}
leaf=accumulate(leafpoints,4);root=accumulate(rootpoints,12)
fields=direct(leaf,root);payload=make_json(leaf,root);payload['specimens']=specs;payload['counts']=counts;profiles={}
def totals(res,i):
 L,S=res
 return sum((grants.get(i,Q(0)) for col,_ in L.values() for _,grants,_ in col.values()),Q(0)),sum((g.get(i,Q(0)) for g,_ in S.values()),Q(0))
for i in leafpoints:
 solo=direct(accumulate({i:leafpoints[i]},4),accumulate({i:rootpoints[i]},12))
 a,b=totals(fields,i);aa,bb=totals(solo,i)
 # mean relative loss from neighboring claims, not a physiological quantity
 loss=.5*(max(0,1-float(a/aa)) if aa else 0)+.5*(max(0,1-float(b/bb)) if bb else 0)
 profiles[str(i)]={'light_share':float(a),'light_alone':float(aa),'root_share':float(b),'root_alone':float(bb),'competition':loss}
payload['profiles']=profiles
payload['overlap']={'leaf_cells':len(leaf),'multi_tree_leaf_cells':sum(len(x)>1 for x in leaf.values()),'soil_cells':len(root),'multi_tree_soil_cells':sum(len(x)>1 for x in root.values())}
name='field.json' if mode=='baseline' else 'field-responsive.json'
(base/'results'/name).write_text(json.dumps(payload,separators=(',',':')))
print(json.dumps({'profiles':profiles,'counts':counts,'overlap':payload['overlap']},indent=2),flush=True)
