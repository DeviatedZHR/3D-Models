"""Run with Blender --factory-startup --offline-mode --disable-autoexec -b -P check_upper.py -- /path/to/master.blend.
Reads proof.json next to this script. No output files, no save, no dependencies on old projects."""
from pathlib import Path
import bpy,numpy as np,json,sys
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
ref=json.loads((P/'proof.json').read_text('utf8'))
path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute and not bpy.app.online_access
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
sc=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.window.scene=sc;bpy.context.view_layer.update()
face=next(o for o in sc.objects if o.name.startswith('S_actor_endminf_face'))
lash=[o for o in sc.objects if o.name.startswith('眼睫 · 13')and not o.hide_render]
assert len(lash)==2
sk=face.data.shape_keys;K=sk.key_blocks
def get(ob):
 return ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
def sample(ob):
 e=get(ob);X=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',X.ravel())
 R=np.array(e.matrix_world)
 return 1000*(X@R[:3,:3].T+R[:3,3])
def tree(A,F):
 ix,inv=np.unique(F.ravel(),return_inverse=True)
 return BVHTree.FromPolygons(A[ix].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
def maxd(A,B):return np.linalg.norm(A-B,axis=1).max()
keys=['26 · 自然眨眼','13 · 眨眼']
def setexpr(code,w):
 for k,key in enumerate(keys):K[key].value=w if code==k else 0
 sk.update_tag();sc.frame_set(sc.frame_current);bpy.context.view_layer.update()
setexpr(0,0)
face.modifiers[-1].show_viewport=False;bpy.context.view_layer.update()
A=sample(face)
left=[878,867,865,866,869,871,873,874,936,933,932]
right=[798,795,777,775,772,771,770,769,773,781,783]
X=np.array(ref['V29'])
error=max(maxd(A[left],X),maxd(A[right],X*[-1,1,1]))
print('Rest upper cage max world delta to V29 in mm',error,flush=True)
assert error<.002
face.modifiers[-1].show_viewport=True;face.modifiers[-1].levels=face.modifiers[-1].render_levels;bpy.context.view_layer.update()
me=get(face).data
T=np.empty((len(me.loop_triangles),3),'i');M=np.empty(len(T),'i')
me.loop_triangles.foreach_get('vertices',T.ravel());me.loop_triangles.foreach_get('material_index',M)
X=sample(face)
bands=[]
for i in [0,1,6]:
 f=T[M==i];q=X[f]
 bands.append(f[((np.abs(q[:,:,0])<78)&(q[:,:,1]<-18)&(q[:,:,2]>1474)&(q[:,:,2]<1538)).all(axis=1)])
assert all(len(b)>0 for b in bands)
for j in (0,1):
 for u in np.arange(9)/8:
  setexpr(j,u);A=sample(face)
  corr=[o.data.shape_keys.key_blocks['32 · V29 上睑弧与随动睫缘'].value for o in (face,*lash)]
  assert max(abs(np.array(corr)-(1-u)))<1e-4
  tr=[tree(A,f)for f in bands]
  pairs=[len(tr[i].overlap(tr[k])) for i,k in [(0,1),(0,2),(1,2)]]
  assert pairs==[0,0,0],(j,u,pairs)
  e=maxd(A[left],A[right]*[-1,1,1]);assert e<.002,e
 print(keys[j],'9 states tested',flush=True)
print('PASS orbital geometry and closure')
