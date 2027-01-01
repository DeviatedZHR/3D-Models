import bpy,sys,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent;cache=p/"Scratch";cache.mkdir(exist_ok=True)
src=next((p.parents[1]/"V43").glob("*-游戏运行版.blend"),None)
if src is None:src=next(p.parent.glob("*-游戏运行版.blend"))
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
ctrl=bpy.data.objects.get("V44 · 接触修正")
if ctrl is not None:
 for key in ["立领回折","长袖与袖口","开襟与腰饰","内裙与侧裙"]:ctrl[key]=0.
 ctrl.update_tag();bpy.context.view_layer.update()
s=bpy.context.scene;s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
def points(o):
 o=o.evaluated_get(dg);P=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',P.ravel());M=np.array(o.matrix_world,'f')
 return P@M[:3,:3].T+M[:3,3]
OB={};out={}
for o in s.objects:
 if o.type!='MESH' or not o.name.startswith('Game_'):continue
 n=int(o.name[5:])
 if n<840 and n not in [559]:continue
 pt=points(o)
 print(o.name,len(o.data.vertices),len(pt),np.round(pt.min(0),3),np.round(pt.max(0),3),[m.name[:22]for m in o.data.materials], [m.name for m in o.modifiers if m.show_viewport],len(o.data.shape_keys.key_blocks)if o.data.shape_keys else 0,flush=True)
 if n not in [844,848,849,850]and not 938<=n<=970:continue
 OB[n]=o;out['p'+str(n)]=pt
 mesh=o.data;mesh.calc_loop_triangles()
 tri=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('vertices',tri.ravel())
 out['i'+str(n)]=tri
 out['w'+str(n)]=np.array([[[g.group,g.weight] for g in v.groups]+[[0,0]]*(4-len(v.groups))for v in o.data.vertices],dtype='f')
 out['g'+str(n)]=np.array([g.name for g in o.vertex_groups])
np.savez(cache/'mesh.npz',**out)
frames=[*range(701,1277),*range(1301,1398)]
verts={n:np.lib.format.open_memmap(cache/(str(n)+'.npy'),dtype='f',mode='w+',shape=(len(frames),*out['p'+str(n)].shape))for n in OB}
for i,f in enumerate(frames):
 s.frame_set(f)
 for n,o in OB.items():verts[n][i]=points(o)
 if i%100==0:print(i,flush=True)
for m in verts.values():m.flush()
sys.path.insert(0,str(p))
from nofit import extract
extract(s,OB,points,cache)
