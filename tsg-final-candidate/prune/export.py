import bpy,sys
from pathlib import Path
out=Path(__file__).resolve().parent
for name in ['pruned','regrown']:
 bpy.ops.wm.open_mainfile(filepath=str(out/(name+'.blend')))
 bpy.ops.object.select_all(action='DESELECT')
 count=0
 for ob in bpy.context.scene.objects:
  role=ob.get('role')
  if role not in ('wood','root','leaves'):continue
  ob.name={'wood':'T0_Wood','root':'T0_Root','leaves':'T0_Near'}[role];ob.data.name=ob.name
  ob.select_set(True);count+=1
  # For baked corner color, glTF multiplies vertex color by material base color.
  # Neutralize the material factor only in the in-memory export scene, not .blend.
  if role in ('wood','leaves'):
   for mat in ob.data.materials:
    mat.diffuse_color=(1,1,1,1)
    if mat.use_nodes:
     for node in mat.node_tree.nodes:
      if node.type=='BSDF_PRINCIPLED':node.inputs['Base Color'].default_value=(1,1,1,1)
 assert count==3
 # Corner colors are already baked into CanopyColor; root may have its own attribute.
 bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_extras=False,export_yup=True)
