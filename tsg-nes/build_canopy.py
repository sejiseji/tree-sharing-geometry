import bpy,sys,json,math,importlib.util
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base))
from response import Field
spec=importlib.util.spec_from_file_location('grow',base.parent/'tsg-canopy-foundation/source/grow.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
args=sys.argv[sys.argv.index('--')+1:];idx=int(args[0]);mode=args[1];out=base/'results'/f'{mode}-{idx}';out.mkdir(parents=True,exist_ok=True)
opts=json.loads((base/'specimens.json').read_text())[idx];opts['seeds']=[opts['seed']]
ctx=Field(base/'results/field.json',idx,opts['origin']) if mode=='responsive' else None
def paint(name,c):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=g.rgb(c)
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=g.rgb(c);p.inputs['Roughness'].default_value=.91;p.inputs['Specular IOR Level'].default_value=.13
 return m
bpy.ops.wm.read_factory_settings(use_empty=True)
g.bark=[paint('Bark'+str(i),c) for i,c in enumerate(['584b3b','695944','786650','514236','827254'])]
g.foliage=[paint('Leaf'+str(i),c) for i,c in enumerate(['254133','31503b','375d40','456b44','527846','61874a','6e934e','799e54','87a75a','96b362'])]
class ResponseTree(g.Tree):
 def __init__(self,opts,seed):
  super().__init__(opts,seed);self.effects={'branches':[],'leaf_density':[],'trunk_scale':1.0,'root_actions':[]}
 def shoot(self,parent,slot,direction,dist,dz,rise,depth,base_r,end,trail=0):
  if ctx:
   st=self.paths[parent][slot]
   def candidate(az):
    p=(st+g.radial(az)*dist+g.Z*dz)*self.scale
    pressure=ctx.other_pressure(p);light=ctx.light(p)
    return (.45*light-.85*pressure,pressure,light)
   azs=[direction,direction-.25,direction+.25] if depth<=2 else [direction]
   selected=max(azs,key=lambda a:candidate(a)[0]-(.07 if a!=direction else 0))
   _,p,l=candidate(selected)
   # Small responses, not forced divergence. Same seed and local random draws.
   fac=max(.66,min(1.03,1-.28*p-.08*(1-l)))
   self.effects['branches'].append([depth,fac,selected-direction,p,l])
   direction=selected;dist*=fac;dz+=dist*.12*p
   base_r*=max(.87,fac**.25);end=min(end,base_r*.90)
  return super().shoot(parent,slot,direction,dist,dz,rise,depth,base_r,end,trail)
 def leaf_spray(self,twig,az):
  if not ctx:return super().leaf_spray(twig,az)
  p=self.paths[twig][-1]*self.scale;light=ctx.light(p);pressure=ctx.other_pressure(p)
  factor=max(.56,min(1,1-.28*pressure-.16*(1-light)))
  old=self.p['leaf_density'];self.p['leaf_density']=old*factor;self.effects['leaf_density'].append(factor)
  try:super().leaf_spray(twig,az)
  finally:self.p['leaf_density']=old
 def limb(self,pts,base_r,end,depth,parent=-1,socket=-1):
  if ctx and depth==0:
   a,b=ctx.away();competition=ctx.profile['competition']
   factor=1-.09*competition;self.effects['trunk_scale']=factor
   # Common trunk bias, smoothly zero at collar; root/branch sockets follow the regenerated axis.
   pts=[p+V((a,b,0))*.17*competition*(j/(len(pts)-1))**1.35 for j,p in enumerate(pts)]
   base_r*=factor;end*=factor
  if ctx and depth==5:
   start=pts[0];v=pts[-1]-start;az=math.atan2(v.y,v.x);length=math.hypot(v.x,v.y)
   new,L=ctx.steer_root(tuple(start*self.scale),az,length*self.scale,pts[-1].z*self.scale-.18)
   fac=L/max(1e-8,length*self.scale);angle=new-az;c,s=math.cos(angle),math.sin(angle)
   pts=[start+V(((p.x-start.x)*c-(p.y-start.y)*s, (p.x-start.x)*s+(p.y-start.y)*c,0))*fac+V((0,0,p.z-start.z)) for p in pts]
   self.effects['root_actions'].append([fac,angle])
  return super().limb(pts,base_r,end,depth,parent,socket)
tree=ResponseTree(dict(opts),opts['seed']);wood,leaves=tree.build(0)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene['recipe']=json.dumps(opts)
# Bake source material colors into immutable per-corner attribute just as the old Canopy export did.
for ob in (wood,leaves):
 mesh=ob.data;attr=mesh.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER')
 for f in mesh.polygons:
  color=mesh.materials[f.material_index].diffuse_color
  for li in f.loop_indices:attr.data[li].color=color
 attr.data.foreach_get('color',[0.]*(len(attr.data)*4)) if False else None
 mesh.color_attributes.render_color_index=0;mesh.color_attributes.active_color=attr
 # Keep color in materials too; sample.py uses exact mesh geometry.
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Canopy.blend'),compress=True)
(out/'effects.json').write_text(json.dumps(tree.effects,separators=(',',':')))
