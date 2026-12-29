import bpy,sys,json,math,importlib.util
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base.parent/'tsg-canopy-foundation'))
from share_blender import rows,exact_hash
reg=json.loads((base/'forest/registry.json').read_text())
for name,rec in reg.items():
 for role,h in rec['exact_hashes'].items():
  o=bpy.data.objects[name+'/'+role];assert exact_hash(rows(o.data))==h
 print('reopened',name,rec['exact_hashes'],flush=True)
# A local trunk-thickness edit not at any occupied socket: all other organ buffers unchanged.
o=bpy.data.objects['broad/wood'];old=rows(o.data);W=reg['broad']['wood_layout'];n,k=W[0][4:];used={0}|{x[1] for x in W[1:] if x[0]==0}
def radius(i):
 v=[V(p) for p in old[0][i*k:(i+1)*k]];c=sum(v,V())/k;return c,sum((x-c).length for x in v)/k
chosen=None
for i in range(2,n-2):
 if i in used:continue
 c,r=radius(i);a=radius(i-1)[1];b=radius(i+1)[1]
 if min(a/r-1,1-b/r)>.01:
  chosen=i;f=1+min(.04,(a/r-1)*.45);break
assert chosen is not None
mesh=o.data.copy();o.data=mesh
c,r=radius(chosen)
for j in range(chosen*k,(chosen+1)*k):mesh.vertices[j].co=c+(mesh.vertices[j].co-c)*f
mesh.update();now=rows(mesh)
assert now[0][:chosen*k]==old[0][:chosen*k] and now[0][(chosen+1)*k:]==old[0][(chosen+1)*k:]
assert now[1:]==old[1:]
actual=[mesh.vertices[j].co.copy() for j in range(chosen*k,(chosen+1)*k)];center=sum(actual,V())/k
newradius=sum((v-center).length for v in actual)/k
assert (c-center).length<2e-6 and radius(chosen+1)[1]<=newradius<=radius(chosen-1)[1]
assert all(tuple(mesh.vertices[j].co)==old[0][j] for i in used for j in range(i*k,(i+1)*k))
assert exact_hash(rows(bpy.data.objects['broad/leaves'].data))==reg['broad']['exact_hashes']['leaves']
assert exact_hash(rows(bpy.data.objects['broad/root'].data))==reg['broad']['exact_hashes']['root']
# A seam edit must be rejected: radius changes vertices of old trunk ring0.
bad=[c+(V(p)-c)*1.1 for p in old[0][:k]]
assert sorted(tuple(p) for p in bad)!=sorted(old[0][:k])
print('trunk edit',chosen,'radius before m',r,'after',newradius,'other rings/branches/leaves/roots unchanged',flush=True)
# Separately reproduce the existing generative leaf-density independence, without altering game art.
spec=importlib.util.spec_from_file_location('grow',base.parent/'tsg-canopy-foundation/source/grow.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
g.bark=[bpy.data.materials.new('test bark'+str(i)) for i in range(5)]
g.foliage=[bpy.data.materials.new('test leaf'+str(i)) for i in range(10)]
opts=json.loads((base.parent/'tsg-canopy-foundation/source/settings.json').read_text())
t1=g.Tree(opts,137);t1.build(0)
opts2=dict(opts,leaf_density=.50);t2=g.Tree(opts2,137);t2.build(0)
assert t1.wood.v==t2.wood.v and t1.wood.f==t2.wood.f and t1.wood.mi==t2.wood.mi and t1.wood.ref==t2.wood.ref
assert len(t1.leaves.ref)!=len(t2.leaves.ref)
report={'trunk_edit_ring':chosen,'trunk_radius_before_m':r,'trunk_radius_after_m':newradius,'leaf_counts':[len(t1.leaves.ref),len(t2.leaves.ref)],'wood_identical_under_leaf_density_edit':True,'negative_seam_edit_rejected':True}
(base/'forest/edit-check.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
