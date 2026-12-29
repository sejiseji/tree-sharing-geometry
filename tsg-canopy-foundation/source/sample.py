"""Meter an opened Canopy file independently of grow.py; never read design coordinates."""
import bpy, json, sys, hashlib
from pathlib import Path
from mathutils import Vector
from array import array

def measured(o,anchor,wood):
    # A layout is an index map, not evidence of actual vertex position.
    layout=json.loads(o['layout'])
    evaluated=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=evaluated.to_mesh()
    try:
        h=hashlib.sha256()
        for group,field,width,kind in [(mesh.vertices,'co',3,'f'), (mesh.loops,'vertex_index',1,'i'),
                                       (mesh.polygons,'loop_total',1,'i'),(mesh.polygons,'material_index',1,'i')]:
            values=array(kind,[0])*(len(group)*width)
            group.foreach_get(field,values)
            if sys.byteorder=='big':values.byteswap()
            h.update(values.tobytes())
        matrix=evaluated.matrix_world.copy()
        matrix.translation-=anchor
        points=[matrix @ v.co for v in mesh.vertices]
        def q(vec): return [round(a*1000000) for a in vec]
        def avg(seq): return sum(seq,Vector())/len(seq)
        records=[];cursor=0;faces=0
        if wood:
            for parent,slot,level,first,N,K in layout:
                if first!=cursor or N<2 or K<3:raise ValueError('Invalid branch layout')
                rings=[]
                for i in range(N):
                    row=points[cursor:cursor+K];cursor+=K
                    c=avg(row)
                    r=sum((p-c).length for p in row)/K
                    rings.append(q(c)+[round(r*1000000)])
                records.append(dict(parent=parent,slot=slot,level=level,rings=rings))
                faces+=(N-1)*K+2
        else:
            for twig,slot,first in layout:
                if first!=cursor:raise ValueError('Invalid leaf layout')
                root=(points[first]+points[first+1])*.5
                tip=points[first+14]
                records.append([twig,slot]+q(root)+q(tip))
                cursor+=15;faces+=9
        if cursor!=len(points) or faces!=len(mesh.polygons):
            raise ValueError('Topology changed: remap and revalidate the layout first.')
        return records,h.hexdigest(),max(round(v.z*1e6) for v in points)
    finally:
        evaluated.to_mesh_clear()

def main():
    target=Path(sys.argv[sys.argv.index('--')+1])
    scene=bpy.context.scene
    if scene.unit_settings.scale_length!=1.0: raise ValueError('Expected metre scale')
    recipe=json.loads(scene['recipe'])
    bpy.context.view_layer.update()
    trees=[]
    for seed in recipe['seeds']:
        def find(role):
            ob,=[o for o in scene.objects if o.get('seed')==seed and o.get('role')==role]
            if ob.hide_render: raise ValueError('Missing render geometry')
            return ob
        wood=find('wood');leaves=find('leaves')
        base=wood.matrix_world.translation
        branches,d1,z1=measured(wood,base,True)
        blades,d2,z2=measured(leaves,base,False)
        print('sample',seed,len(branches)-9,'branches,',len(blades),'leaves,',max(z1,z2)*1e-6,'m')
        trees.append(dict(seed=seed,woodSHA=d1,leafSHA=d2,branches=branches,leaves=blades,top=max(z1,z2)))
    if sum(o.get('role') in ('wood','leaves') for o in scene.objects)!=len(trees)*2:
        raise ValueError('Unexpected specimen count')
    report=dict(schema='canopy/1',unit='um',height=round(recipe['base_height_m']*1e6),
                scaffolds=recipe['scaffolds'],trees=trees)
    with target.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(report,f,separators=(',',':'),sort_keys=True)
        f.write('\n')

if __name__=='__main__':main()
