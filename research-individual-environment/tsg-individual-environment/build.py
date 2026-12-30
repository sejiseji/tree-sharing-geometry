import bpy,sys,math,json,importlib.util
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('grow',D.parent.parent/'tsg-canopy-foundation/source/grow.py'); g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
# Individual parameters. Same broadleaf generative family and organ connectivity, no scaled copies.
specs=[
dict(seed=137,base_height_m=7.25,spread=1.25,scaffolds=11,laterals=5,leaf_density=1.12,leaf_size=1.12,stem=1.48,bias=.12,az=0,lower=1.20,upper=.89,rise=.64),
dict(seed=521,base_height_m=10.9,spread=.71,scaffolds=9,laterals=4,leaf_density=.88,leaf_size=.76,stem=.72,bias=.08,az=1.2,lower=.67,upper=1.02,rise=1.32),
dict(seed=291,base_height_m=8.35,spread=1.02,scaffolds=7,laterals=4,leaf_density=.66,leaf_size=1.06,stem=1.03,bias=.68,az=0,lower=.88,upper=1.12,rise=.89)
]
i=int(sys.argv[sys.argv.index('--')+1]); opts=specs[i]
sys.path.insert(0,str(D))
from response import Field
ctx=Field(D/'results/field.json',i,json.loads((D/'specimens.json').read_text())[i]['origin'])
bpy.ops.wm.read_factory_settings(use_empty=True)
g.palettes()
class Individual(g.Tree):
 def limb(self,pts,base,end,depth,parent=-1,socket=-1):
  if depth==0:
   pts=[p+g.radial(self.p['az'])*self.p['bias']*(j/(len(pts)-1))**1.7 for j,p in enumerate(pts)]
   base*=self.p['stem'];end*=self.p['stem']
   a,b=ctx.away();competition=ctx.profile['competition']
   pts=[p+V((a,b,0))*.17*competition*(j/(len(pts)-1))**1.35 for j,p in enumerate(pts)]
   fac=1-.09*competition;base*=fac;end*=fac
  if depth==5:
   start=pts[0];v=pts[-1]-start;az=math.atan2(v.y,v.x);length=math.hypot(v.x,v.y)
   new,L=ctx.steer_root(tuple(start*self.scale),az,length*self.scale,pts[-1].z*self.scale-.18)
   fac=L/max(1e-8,length*self.scale);angle=new-az;c,s=math.cos(angle),math.sin(angle)
   pts=[start+V(((p.x-start.x)*c-(p.y-start.y)*s,(p.x-start.x)*s+(p.y-start.y)*c,0))*fac+V((0,0,p.z-start.z)) for p in pts]
  return super().limb(pts,base,end,depth,parent,socket)
 def shoot(self,parent,slot,direction,dist,dz,rise,depth,base,end,trail=0):
  if depth==1:
   t=slot/36
   factor=self.p['lower']*(1-t)+self.p['upper']*t
   # Open side vs suppressed side; individual light-direction preference, not a solved environment.
   factor*=1+self.p['bias']*.68*math.cos(direction-self.p['az'])
   dist*=factor;dz*=self.p['rise']
  if depth>=2:
   dist*=1+self.p['bias']*.15*math.cos(direction-self.p['az'])
  st=self.paths[parent][slot]
  def candidate(az):
   p=(st+g.radial(az)*dist+g.Z*dz)*self.scale
   pressure=ctx.other_pressure(p);light=ctx.light(p)
   return (.45*light-.85*pressure,pressure,light)
  azs=[direction,direction-.25,direction+.25] if depth<=2 else [direction]
  selected=max(azs,key=lambda a:candidate(a)[0]-(.07 if a!=direction else 0))
  _,p,l=candidate(selected);fac=max(.66,min(1.03,1-.28*p-.08*(1-l)))
  direction=selected;dist*=fac;dz+=dist*.12*p;base*=max(.87,fac**.25);end=min(end,base*.90)
  return super().shoot(parent,slot,direction,dist,dz,rise,depth,base,end,trail)
 def leaf_spray(self,twig,az):
  p=self.paths[twig][-1]*self.scale
  factor=max(.56,min(1,1-.28*ctx.other_pressure(p)-.16*(1-ctx.light(p))))
  old=self.p['leaf_density'];self.p['leaf_density']=old*factor
  try:super().leaf_spray(twig,az)
  finally:self.p['leaf_density']=old
tree=Individual(opts,opts['seed']);w,l=tree.build(0)
# Actual topology, coordinates, and per-organ sockets retained.
out=D/'results'/f'responsive-{i}';out.mkdir(exist_ok=True)
bpy.context.scene['recipe']=json.dumps(opts)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Canopy.blend'),compress=True)
(out/'recipe.json').write_text(json.dumps(opts,indent=2))
# stats from actual mesh bounds and branch structure
from mathutils import Vector
pts=[v.co for v in l.data.vertices]
s={"height":max(v.z for v in pts),"crown_width":max(v.x for v in pts)-min(v.x for v in pts),"crown_depth":max(v.y for v in pts)-min(v.y for v in pts),"leaf_count":len(tree.leaves.ref),"main_branches":sum(r[2]==1 for r in tree.wood.ref),"branch_organs":sum(1<=r[2]<=4 for r in tree.wood.ref),"trunk_diameter":2*tree.radii[0][5]*tree.scale}
(out/'shape.json').write_text(json.dumps(s,indent=2));print(s,flush=True)
