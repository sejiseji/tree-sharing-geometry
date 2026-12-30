"""Independent pixel/union audit using actual Blender-decoded Godot PNGs."""
import bpy,numpy as np,json,sys,hashlib,collections
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]);d=p/'cedar';a=json.loads((d/'forest-runtime.json').read_text());W,H=a['width'],a['height'];T=a['tile']
def read(f):
 im=bpy.data.images.load(str(f),check_existing=False);im.colorspace_settings.name='Non-Color'
 w,h=im.size;v=np.empty(w*h*4,np.float32);im.pixels.foreach_get(v);bpy.data.images.remove(im)
 return np.rint(np.clip(v.reshape(h,w,4)[::-1,:,:3],0,1)*255).astype(np.int16)
summary=[];changed_outside=0;support_over_sum=0;tri_total=0;states=collections.Counter()
for row in a['rows']:
 i=row['index'];lo=read(d/f'forest-direct-{i:03d}.png');hi=read(d/f'forest-selected-{i:03d}.png')
 dif=np.max(abs(lo-hi),axis=2)>0
 support=np.zeros((H,W),dtype=bool)
 for x,y,X,Y in row['rects']:support[y*T:Y*T,x*T:X*T]=True
 bound=int(support.sum());actual=int(dif.sum());o=int((dif&~support).sum())
 assert bound==row['bound'] and o==0 and actual<=bound,(i,actual,o,bound)
 assert bound<=int(W*H*a['budget_fraction'])
 if row['reason']=='unsupported':assert all(n==0 for n in row['levels']) and actual==0
 if row['observation'].get('move_tree'):assert row['fresh']
 states.update(row['levels'])
 support_over_sum+=int(row.get('sum_part_bounds',0)>int(W*H*a['budget_fraction']))
 tri_total+=row['triangle_cost'];changed_outside+=o
 summary.append({'index':i,'levels':row['levels'],'support':bound,'actual_changed':actual,'outside':o,'sum_support':row.get('sum_part_bounds',0),'reused':not row['fresh'] and row['cell']>=0,'triangles':row['triangle_cost']})
out={'observations':len(summary),'images_compared_pixels':len(summary)*W*H,'level_counts':dict(states),'changed_outside_total':changed_outside,'union_admits_over_sum':support_over_sum,'total_direct_leaf_triangles':len(summary)*4*a['costs'][0],'total_selected_leaf_triangles':tri_total,'cell_reuses':sum(x['reused'] for x in summary),'max_actual_fraction':max(x['actual_changed']/(W*H) for x in summary),'max_ratio_support':max((x['actual_changed']/x['support'] if x['support'] else 0.) for x in summary),'observations_detail':summary}
(p/'forest-verification.json').write_text(json.dumps(out,indent=2)+'\n')
print({k:v for k,v in out.items() if k!='observations_detail'})
