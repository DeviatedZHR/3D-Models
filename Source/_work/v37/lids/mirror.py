import bpy,sys,numpy as np,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v36/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1);bpy.context.view_layer.update()
O=s.objects;face=next(o for o in O if o.name.startswith('S_actor_endminf_face'))
K=face.data.shape_keys.key_blocks
def dump(o):
 print(o.name,o.type,[m.name for m in o.material_slots])
 if not o.data.shape_keys:return
 ke=o.data.shape_keys
 for i,k in enumerate(ke.key_blocks):print(i,k.name,round(k.value,3),k.vertex_group)
 if ke.animation_data:
  for fc in ke.animation_data.drivers:
   d=fc.driver
   print(fc.data_path,d.expression,' '.join(t.name+'='+str(t.targets[0].data_path) for t in d.variables))

from mathutils.bvhtree import BVHTree
ctl=bpy.data.objects.new('V37 ctrl',None);s.collection.objects.link(ctl)
for k in 'gazeX gazeY smile joy surprise puzzled focus blink'.split():ctl[k]=0.
apply=runpy.run_path(str(p/'apply.py'))['apply'];print(apply(s,ctl))
def tree(P,F):
 ix,inv=np.unique(F.ravel(),return_inverse=True)
 return BVHTree.FromPolygons(P[ix].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
def sample(ob):
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',X.ravel())
 R=np.array(e.matrix_world);return 1000*(X@R[:3,:3].T+R[:3,3])
face.modifiers[-1].show_viewport=False;bpy.context.view_layer.update()
left=[878,867,865,866,869,871,873,874,936,933,932]
right=[798,795,777,775,772,771,770,769,773,781,783]
X=np.array(json.loads((p.parents[1]/'v35/eyes/proof.json').read_text('utf8'))['V29'])
def maxd(A,B):return np.linalg.norm(A-B,axis=1).max()
def read(w=0,j=0,r=.09):
 ctl['lidRest']=float(r);ctl['blink']=float(w);ctl['joy']=float(j)
 ctl.update_tag();bpy.context.view_layer.update()
 return sample(face)
A=read(r=0)
checks=[]
for j in (0,1):
 for w in np.arange(9)/8:
  P=read(w,j)
  checks.append(dict(joy=j,blink=w,mirror=maxd(P[left],P[right]*[-1,1,1]),maxd_to_rest_mm=maxd(P[left],A[left])))
Q={'rest_mm':max(maxd(A[left],X),maxd(A[right],X*[-1,1,1])),'samples':checks}
print('rest and mirror',Q['rest_mm'],max(r['mirror']for r in checks))
(p/'mirror.json').write_text(json.dumps(Q,ensure_ascii=False,default=float),'utf8')
