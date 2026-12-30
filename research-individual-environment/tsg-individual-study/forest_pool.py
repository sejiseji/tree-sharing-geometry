"""FOCS: partition each saved mesh into four semantic channels, pool exact connectivity across trees.
No geometry deduplication, environmental independence, physical validity or general glTF compression claim."""
import bpy,sys,json,math,hashlib,struct
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;out=base/'forest'
sys.path.insert(0,str(base.parent.parent/'tsg-canopy-foundation'))
from organ_codec import encode,decode
from share_blender import rows,exact_hash
bpy.ops.wm.read_factory_settings(use_empty=True)
trees={}
for name,source,x,y in [('broad','results/0/shared.blend',-9.5,0),('open','results/1/shared.blend',0,0),('lean','results/2/shared.blend',8.2,0)]:
    with bpy.data.libraries.load(str(base/source),link=False) as (src,dst):
        dst.objects=list(src.objects)
    tree={}
    for ob in dst.objects:
        role=ob.get('role')
        if role not in ('wood','leaves','root'):continue
        bpy.context.scene.collection.objects.link(ob)
        ob.name=f'{name}/{role}';ob.location+=V((x,y,0))
        tree[role]=ob
    assert set(tree)=={'wood','leaves','root'}
    trees[name]=tree
def slice_data(data,vs,ve,fs,fe):
 v,f,m,s,c=data
 cs=sum(map(len,f[:fs]));ce=cs+sum(map(len,f[fs:fe]))
 local=[tuple(j-vs for j in row) for row in f[fs:fe]]
 assert all(0<=j<ve-vs for row in local for j in row)
 return (v[vs:ve],local,m[fs:fe],s[fs:fe],None if c is None else c[cs:ce])
def join(pieces):
 v=[];f=[];m=[];s=[];c=[] if pieces[0][4] is not None else None
 for vv,ff,mm,ss,cc in pieces:
  offset=len(v);v+=vv;f+= [tuple(i+offset for i in row) for row in ff];m+=mm;s+=ss
  if c is not None:c+=cc
  else:assert cc is None
 return v,f,m,s,c
def partition(tree):
 data={r:rows(o.data) for r,o in tree.items()}
 w=json.loads(tree['wood']['layout']);l=json.loads(tree['leaves']['layout']);r=json.loads(tree['root']['layout'])
 blocks=[]
 for par,slot,level,first,N,K in w:blocks.append((first,N*K,(N-1)*K+2))
 def part(i,j):
  vs=blocks[i][0];ve=blocks[j][0] if j<len(blocks) else len(data['wood'][0])
  fs=sum(b[2] for b in blocks[:i]);fe=fs+sum(b[2] for b in blocks[i:j])
  return slice_data(data['wood'],vs,ve,fs,fe),[(p-vs,n,f) for p,n,f in blocks[i:j]]
 assert w[0][2]==0 and all(x[2]==5 for x in w[1:9]) and all(1<=x[2]<=4 for x in w[9:])
 return {'trunk':part(0,1),'root_flare':part(1,9),'branch':part(9,len(w)),
         'leaf':(data['leaves'],[(p,15,9) for _,_,p in l]),
         'root_underground':(data['root'],[(x['first'],x['rings']*x['sides'],x['face_count']) for x in r])},data
reg={};allorig={};allparts={};metrics={}
for name,tree in trees.items():
 allparts[name],allorig[name]=partition(tree)
 reg[name]={'wood_layout':json.loads(tree['wood']['layout']),'leaf_layout':json.loads(tree['leaves']['layout']),'root_layout':json.loads(tree['root']['layout']),
            'transform':list(tree['wood'].location),'channels':{}}
recovered={name:{} for name in trees}
for channel in ['trunk','branch','leaf','root_flare','root_underground']:
 pieces=[];blocks=[];solo=[];off=0;cursor_f=0;cursor_c=0
 for name in trees:
  a,b=allparts[name][channel]
  reg[name]['channels'][channel]=dict(v0=off,nv=len(a[0]),f0=cursor_f,nf=len(a[1]),c0=cursor_c,nc=sum(map(len,a[1])))
  pieces.append(a);blocks.extend((i+off,n,f) for i,n,f in b)
  off+=len(a[0]);cursor_f+=len(a[1]);cursor_c+=sum(map(len,a[1]))
  _,stat=encode(*a[:4],b,colors=a[4]);solo.append(stat)
 whole=join(pieces);payload,stat=encode(*whole[:4],blocks,colors=whole[4]);(out/(channel+'.tsgo')).write_bytes(payload)
 restored=decode(payload);assert whole==restored
 stat['independent_template_count']=sum(s['templates'] for s in solo)
 stat['independent_shared_bytes']=sum(s['shared_arrays_bytes'] for s in solo)
 stat['independent_shared_zlib_bytes']=sum(s['shared_zlib_bytes'] for s in solo)
 metrics[channel]=stat
 for name in trees:
  b=reg[name]['channels'][channel]
  s=slice_data(restored,b['v0'],b['v0']+b['nv'],b['f0'],b['f0']+b['nf'])
  assert s==allparts[name][channel][0]
  recovered[name][channel]=s
def mesh_reconstruct(ob,data):
 old=ob.data;new=bpy.data.meshes.new(ob.name+' • FOCS')
 new.from_pydata(data[0],[],data[1])
 for m in old.materials:new.materials.append(m)
 new.polygons.foreach_set('material_index',data[2]);new.polygons.foreach_set('use_smooth',data[3])
 if data[4] is not None:
  attr=new.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER')
  attr.data.foreach_set('color',[x for rgba in data[4] for x in rgba]);new.color_attributes.active_color=attr;new.color_attributes.render_color_index=0
 new.update();ob.data=new
 assert rows(new)==data
for name,tree in trees.items():
 re=recovered[name];geometry={'wood':join([re['trunk'],re['root_flare'],re['branch']]),'leaves':re['leaf'],'root':re['root_underground']}
 assert all(geometry[r]==allorig[name][r] for r in geometry)
 for role,ob in tree.items():mesh_reconstruct(ob,geometry[role])
 reg[name]['exact_hashes']={r:exact_hash(rows(o.data)) for r,o in tree.items()}
 # Independent measured trunk radius profile; do not claim radius+center reconstructs all original float positions.
 w=reg[name]['wood_layout'][0];N,K=w[4:]
 vs=geometry['wood'][0][:N*K]
 radii=[];centers=[]
 for j in range(N):
  ring=[V(x) for x in vs[j*K:(j+1)*K]];c=sum(ring,V())/K
  centers.append(list(c));radii.append(sum((v-c).length for v in ring)/K)
 reg[name]['trunk_profile']={'radius_m':radii,'centers_m':centers}
# Negative: a common connectivity type does not certify geometric socket compatibility.
def ringcenter(geometry,record,slot):
 _,_,_,first,N,K=record
 return sum((V(x) for x in geometry[first+slot*K:first+(slot+1)*K]),V())/K
a,b=reg['broad'],reg['open']
a0=allorig['broad']['wood'][0];b0=allorig['open']['wood'][0]
same_topology=allparts['broad']['trunk'][0][1]==allparts['open']['trunk'][0][1]
assert same_topology
# Select an actual broad primary branch and compare its observed root with the other trunk's corresponding socket.
errors=[]
for rec in a['wood_layout'][9:]:
 if rec[0]!=0:continue
 slot=rec[1];child=ringcenter(a0,rec,0);target=ringcenter(b0,b['wood_layout'][0],slot)
 errors.append((child-target).length)
assert max(errors)>2e-6
# Trunk thickness substitution also invalidates exact rootstock rim equality.
ka=a['wood_layout'][0][5];kb=b['wood_layout'][0][5]
seam_equal=sorted(a0[:ka])==sorted(b0[:kb]);assert not seam_equal
summary={'metrics':metrics,'negative':{'same_trunk_topology':same_topology,'cross_tree_branch_socket_max_gap_m':max(errors),'root_seam_equal':seam_equal}}
(out/'registry.json').write_text(json.dumps(reg,separators=(',',':')))
(out/'metrics.json').write_text(json.dumps(summary,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'decoded-forest.blend'),compress=True)
print(json.dumps(summary,indent=2),flush=True)
