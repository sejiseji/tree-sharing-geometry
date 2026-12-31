"""Canopy / deterministic broadleaf study. Blender 4.3.2, no add-ons.
Run from CLI with -- settings.json EMPTY_OUTPUT_DIR . See README.
"""
import bpy, math, json, sys
from mathutils import Vector
from pathlib import Path
from math import cos, sin, radians, tau, pi
from random import Random
V = Vector
Z=V((0,0,1))
PHI = pi*(3-math.sqrt(5))
def radial(a):
    return V((cos(a),sin(a),0))
def rgb(s):
    def lin(x):
        return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
    return (*[lin(int(s[k:k+2],16)/255) for k in (0,2,4)],1)
def paint(name,c,light=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=rgb(c)
    n=m.node_tree.nodes; link=m.node_tree.links.new
    p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgb(c)
    p.inputs['Roughness'].default_value=.79
    p.inputs['Specular IOR Level'].default_value=.17
    if light:
        t=n.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=rgb(c); t.location=(-75,-390)
        a=n.new('ShaderNodeMixShader'); a.inputs[0].default_value=light; a.location=(215,100)
        out=n.get('Material Output'); out.location=(430,100)
        link(p.outputs[0],a.inputs[1]);link(t.outputs[0],a.inputs[2]);link(a.outputs[0],out.inputs[0])
    return m
def palettes():
    global bark,foliage
    bark=[paint('Bark • '+str(i),c) for i,c in enumerate(['674335','734D39','7E5843','603C32','885D43'])]
    foliage=[paint('Leaf • '+str(i),c,.20) for i,c in enumerate(['245453','236053','2F6E52','3F8150','51954C','70A441','89B445','AABD48','BECC61','C9D45A'])]
class Buffer:
    def __init__(self):
        self.v=[];self.f=[];self.mi=[];self.ref=[]
    def face(self,indices,c):
        self.f.append(indices);self.mi.append(c)
    def emit(self,collection,name,mats,dx,role,seed):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f);mesh.update()
        for m in mats: mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.mi)
        if role=='wood':
            mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
        obj=bpy.data.objects.new(name,mesh)
        collection.objects.link(obj);obj.location=(dx,0,0)
        obj['role']=role;obj['seed']=seed
        # Indices and parentage, never target coordinates.
        obj['layout']=json.dumps(self.ref,separators=(',',':'))
        return obj
class Tree:
    def __init__(self,opts,seed):
        self.p=opts;self.r=Random(seed)
        self.h=opts['base_height_m'];self.scale=self.h/5
        self.wood=Buffer();self.leaves=Buffer()
        self.seed=seed;self.paths=[];self.radii=[]
        self.wind=radial(self.r.uniform(0,tau))*self.r.uniform(.1,.55)
    def limb(self,pts,base,end,depth,parent=-1,socket=-1):
        """Create a tapered polygon tube along an ordered path; radius in design metres."""
        ident=len(self.paths);self.paths.append(pts)
        W=self.wood;side=[16,11,8,6,5,9][depth]; n=len(pts)-1
        W.ref.append([parent,socket,depth,len(W.v),n+1,side])
        rng=Random(self.seed*10000000+ident*977+6)
        color=[rng.choices([0,1,2,3,4],[21,44,14,15,6])[0] for k in range(side)]
        rho=[]
        for i,p in enumerate(pts):
            tang=(pts[min(n,i+1)]-pts[max(0,i-1)]).normalized()
            if i==0: a=tang.orthogonal().normalized()
            else: a=(a-tang*a.dot(tang)).normalized()
            b=tang.cross(a).normalized()
            u=i/n;rad=end+(base-end)*(1-u)**(.86 if depth<2 else 1.02)
            if depth==0: rad*=1+.59*math.exp(-u*26)
            if depth==1: rad*=1+.13*math.exp(-u*26)
            rho.append(rad)
            I=len(W.v)
            for k in range(side):
                t=tau*k/side+.19*u
                W.v.append(tuple((p+rad*(a*cos(t)+b*sin(t)))*self.scale))
            if not i: W.face(tuple(reversed(range(I,I+side))),0)
            else:
                for k in range(side):
                    m=(k+1)%side
                    W.face((I-side+k,I-side+m,I+m,I+k), color[k])
            if i==n: W.face(tuple(range(I,I+side)),1)
        self.radii.append(rho)
        return ident
    def shoot(self,parent,slot,direction,dist,dz,rise,depth,base,end,trail=0):
        """Compact cubic guides: depart in parent direction, open out, turn towards light."""
        R=self.r;u=R.uniform; d=radial(direction);side=Z.cross(d)
        start=self.paths[parent][slot];N=[0,12,8,6,8][depth]
        bend=u(-.26,.26)*dist
        tip=start+dist*d+Z*dz+side*bend*.32
        a=start+d*dist*u(.18,.39)+Z*(dz*.36-rise)+side*bend
        b=tip-d*dist*u(.15,.45)-Z*(dz*.23+rise*.52)+side*bend*u(-.9,1.1)
        if depth==1:
            a.z+=u(.05,.34); b.z+=u(-.25,.22)
        pts=[]
        for i in range(N+1):
            t=i/N;w=1-t
            p=start*w**3+a*(3*t*w*w)+b*(3*t*t*w)+tip*t**3
            p+=sin(t*pi)*min(.067,dist*.05)*(u(-.83,.83)*Z+u(-1,1)*side+u(-.5,.5)*d)
            p+=self.wind*trail*t
            pts.append(p)
        return self.limb(pts,base,end,depth,parent,slot)
    def leaf_spray(self,twig,az):
        # Short alternate sprays. Independent RNG: leaf controls can't change later branches.
        rng=Random(self.seed*100000+twig);u=rng.uniform
        path=self.paths[twig]; count=max(3,round(u(6.5,10.2)*self.p['leaf_density']))
        hue=int((path[-1].z-2)*1.15+u(.65,3.5))
        for j in range(count):
            idx=2+round((len(path)-3)*j/(count-1))
            root=path[idx];along=(path[idx]-path[idx-1]).normalized()
            theta=az+pi*j+.43*j+u(-.38,.38)
            d=(radial(theta)+along*u(.13,.78)+Z*u(-.38,.51)).normalized()
            cross=Z.cross(d).normalized()
            normal=d.cross(cross); twist=u(-.92,.92)
            w=(cross*cos(twist)+normal*sin(twist)).normalized()
            normal=d.cross(w)
            size=u(.128,.221)*self.p['leaf_size']*(.82 if j==count-1 else 1)
            rw=size*u(.203,.29);curve=size*u(.08,.24)
            rise=size*u(-.26,.24)
            c=max(0,min(len(foliage)-2,hue+rng.choice([-1,0,0,0,1,2])+int(j/count*2)))
            B=self.leaves; pos=len(B.v)
            B.ref.append([twig,idx,pos])
            def v(point): B.v.append(tuple(point*self.scale))
            # One narrow petiole in contact with its host, then a folded blade with pointed tip.
            v(root+w*size*.009);v(root-w*size*.009)
            for row,(t,f) in enumerate([(.14,.056),(.36,.93),(.63,1),(.84,.56)]):
                cc=root+d*size*t+normal*(rise*t*t+curve*t*(1-t))
                v(cc+w*rw*f+normal*rw*f*.29)
                v(cc)
                v(cc-w*rw*f+normal*rw*f*.29)
                k=pos+2+3*row
                if row==0: B.face((pos,pos+1,k+2,k+1,k),max(0,c-2))
                else:
                    B.face((k-3,k-2,k+1,k),c)
                    B.face((k-2,k-1,k+2,k+1),c+1)
            v(root+d*size+normal*rise)
            B.face((k,k+1,k+3),c);B.face((k+1,k+2,k+3),c+1)
    def crown(self,tree):
        r=self.r;u=r.uniform
        # Scaffolds at divergent azimuths, lobed crown rather than a sphere.
        theta=u(0,tau);spread=self.p['spread'];count=self.p['scaffolds']
        phase=u(0,tau);side=u(.76,1.15)
        for i in range(count):
            f=i/(count-1)
            pick=round(8+f*21+u(-.53,.53))
            az=theta+i*PHI+u(-.39,.39)
            elong=u(.72,1.15)*(1+.16*cos(az-phase))
            dist=(1.77-.92*f)*spread*elong
            # The lower boughs have room for a second tier on the outside.
            dz=(1.06-.31*f)*u(.58,1.39)+.27*sin(az-phase)
            primary=self.shoot(tree,pick,az,dist,dz,u(-.15,.3),1,
                self.radii[tree][pick]*u(.47,.69),.017,.4)
            self.sidearms(primary,az,f)
        self.sidearms(tree,theta+1,1,True)
    def sidearms(self,primary,az,f,top=False):
        r=self.r;u=r.uniform
        lat=self.p['laterals']+r.choice([-1,0,0,1])
        for j in range(lat):
            t=j/(lat-1)
            slot=round((29+7*t) if top else (4+8*t))
            theta=az+((j*PHI) if top else (-1)**j*u(.67,1.51))
            if j==lat-1 and not top: theta=az+u(-.45,.45)
            B=self.radii[primary][slot]
            dist=u(.45,.92)*self.p['spread']*(1.16-.37*f)
            height=u(.26,.96)*(.94 if not top else .39)
            if t>.55 and not top: height-=u(.03,.40)
            # Broken silhouette, some laterals are nearly horizontal.
            axis=self.shoot(primary,slot,theta,dist,height,u(-.04,.18),2,min(B*.87,.036),.006,.17)
            for k in range(r.randint(4,6)):
                v=min(8,3+k)
                a=theta+(-1)**k*u(.48,1.64)
                if v==8 or k==5: a=theta+u(-.38,.38)
                shoot=self.shoot(axis,v,a,u(.22,.49)*self.p['spread'],u(-.06,.56),
                    u(-.02,.09),3,min(.012,self.radii[axis][v]*.91),.0034,.055)
                for m in [2,4,5,6]:
                    ang=a+(-1)**m*u(.4,1.83) if m!=6 else a+u(-.49,.49)
                    tip=self.shoot(shoot,m,ang,u(.12,.34),u(-.125,.305),u(-.03,.06),
                                   4,min(.005,self.radii[shoot][m]*.86),.0018)
                    self.leaf_spray(tip,ang+pi/2)
    def build(self,dx):
        R=self.r;u=R.uniform
        a=u(0,tau); b=u(0,tau);bias=radial(a)*u(.04,.37)
        def at(t):
            p=Z*(4.83*t)+self.wind*(t**1.45)+bias*t+.21*radial(b)*sin(t*tau*1.22)*t**.43
            p+=radial(a-1.4)*.11*sin(t*tau*1.49)+radial(u(0,tau))*(.018*sin(pi*t))
            return p
        stem=self.limb([at(i/36) for i in range(37)],.193,.009,0)
        for j in range(8):
            direction=PHI*j+u(-.2,.2)
            points=[self.paths[0][1],radial(direction)*.208+Z*.066,
                    radial(direction+u(-.19,.19))*u(.3,.51)+Z*u(-.013,.029),
                    radial(direction+.13)*u(.58,.92)-Z*.056]
            self.limb(points,u(.08,.129),.014,5,stem,1)
        self.crown(stem)
        name=f'{self.seed:04d}'
        col=bpy.data.collections.new('Seed '+name); bpy.context.scene.collection.children.link(col)
        wood=self.wood.emit(col,'Branches '+name,bark,dx,'wood',self.seed)
        leaves=self.leaves.emit(col,'Leaves '+name,foliage,dx,'leaves',self.seed)
        for obj in [wood,leaves]: obj['size_m']=self.h
        print('Tree',name,len(self.paths)-9,'branches',len(self.leaves.ref),'leaves',flush=True)
        return wood,leaves

def setup(opts):
    if not 1<=len(opts['seeds'])<=3 or len(set(opts['seeds']))!=len(opts['seeds']): raise ValueError('Set 1-3 different seeds')
    if not all(type(s)==int and 0<=s<=999999 for s in opts['seeds']): raise ValueError('seed')
    for key,lo,hi in [('base_height_m',1,20),('spread',.7,1.25),('scaffolds',6,12),('laterals',4,7),('leaf_density',.4,1.5),('leaf_size',.65,1.35)]:
        if not lo<=opts[key]<=hi: raise ValueError(key)
    for key in ['scaffolds','laterals']:
        if type(opts[key])!=int: raise ValueError(key)
    scene=bpy.context.scene
    scene.name='Canopy • Seed study';scene.unit_settings.system='METRIC'
    scene['recipe']=json.dumps(opts,sort_keys=True)
    p=scene.render;p.engine='CYCLES';p.resolution_percentage=100
    p.image_settings.file_format='PNG';p.image_settings.color_mode='RGB'
    scene.cycles.samples=64;scene.cycles.use_adaptive_sampling=False;scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Sky • diffuse')
    scene.world.use_nodes=True
    sky=scene.world.node_tree.nodes.get('Background')
    sky.inputs[0].default_value=(.77,.86,1,1); sky.inputs[1].default_value=1.08
    H=opts['base_height_m'];s=H/5
    palettes()
    grove=[]
    for j,seed in enumerate(opts['seeds']):grove.append(Tree(opts,seed).build(0))
    W=max(2*max(abs(p[0]) for p in obj.bound_box) for _,obj in grove)
    Htop=max(max(p[2] for p in obj.bound_box) for _,obj in grove)
    gap=W+s*.12;n=len(grove)
    # Same orthographic scale; space crowns rather than root centres.
    extents=[(min(v[0] for v in obj.bound_box),max(v[0] for v in obj.bound_box)) for _,obj in grove]
    width=sum(hi-lo for lo,hi in extents)+s*(1.0+(n-1)*.73)
    offset=-width/2+.50*s
    for pair,(lo,hi) in zip(grove,extents):
        for obj in pair: obj.location.x=offset-lo
        offset+=hi-lo+.73*s
    studio=bpy.data.collections.new('Studio');scene.collection.children.link(studio)
    def stage(item,name,l,look):
        obj=bpy.data.objects.new(name,item);studio.objects.link(obj);obj.location=V(l)
        obj.rotation_euler=(V(look)-obj.location).to_track_quat('-Z','Y').to_euler()
        return obj
    floor=bpy.data.meshes.new('Ivory')
    floor.from_pydata([(s*x,s*y,-.004*s) for x,y in [(-160,-160),(160,-160),(160,160),(-160,160)]],[],[(0,1,2,3)])
    floor.materials.append(paint('Paper','E5DFCD'))
    ground=bpy.data.objects.new('Ground',floor);studio.objects.link(ground);ground.display_type='WIRE'
    for label,pos,power,angle,hue in [('Daybreak',(-5,-3,8),4,12,(1,.84,.61)),('Halo',(2,4,4),2.35,27,(1,.89,.72))]:
        sun=bpy.data.lights.new(label,'SUN');sun.energy=power;sun.angle=radians(angle);sun.color=hue
        stage(sun,label,V(pos)*s,(0,0,0))
    cam=bpy.data.cameras.new('Triptych');cam.type='ORTHO'
    target=V((0,0,Htop*.48));scene.camera=stage(cam,'Triptych',target+V((0,-18,3))*s,target)
    cam.ortho_scale=max(width,Htop+1.24*s)
    p.resolution_x=n*900;p.resolution_y=round(p.resolution_x*(Htop+1.24*s)/cam.ortho_scale)
    obj=grove[len(grove)//2][0];focus=V((obj.location.x,0,Htop*.46))
    # Closer reverse angle of one specimen, same light.
    alt=bpy.data.cameras.new('Reverse');alt.type='ORTHO';alt.ortho_scale=max(gap,Htop+1.1*s)
    stage(alt,'Reverse',focus+V((8,14,5.5))*s,focus)
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.overlay.show_overlays=False
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
                sp.region_3d.view_distance=cam.ortho_scale; sp.region_3d.view_location=target
                sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
                sp.region_3d.view_perspective='ORTHO'
    return scene

def main():
    if not bpy.app.background: raise RuntimeError("Use Blender CLI in a fresh session, not the foreground editor.")
    args=sys.argv[sys.argv.index('--')+1:]
    src=Path(args[0]).resolve(); out=Path(args[1]).resolve()
    opts=json.loads(src.read_text(encoding='utf-8'))
    out.mkdir(parents=True,exist_ok=True)
    if (out/'Canopy.blend').exists():raise FileExistsError('Specify a new folder.')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=setup(opts);scene.render.filepath='//Canopy.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Canopy.blend'),compress=True)
if __name__=='__main__': main()
