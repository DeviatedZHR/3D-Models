from pathlib import Path
import bpy,sys,numpy as np,json,hashlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
path=Path(args[0]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
for sc in list(bpy.data.scenes):
 if sc!=s:bpy.data.scenes.remove(sc)
bpy.data.orphans_purge(do_recursive=True)
H=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('银发 ·')]
cloth=[o for o in s.objects if o.type=='MESH' and not o.hide_render and (o.name.startswith(('31 · ','33 · ')) or o.name.startswith('视频补件'))]
skin=[o for o in s.objects if not o.hide_render and o.name.startswith(('S_actor_endminf_body_01_lod0','S_actor_endminf_face_01_lod0','肩颈 · 挂领','手掌与前臂','双腿 ·','眼睫 · 13','锁骨 ·')) and o.type=='MESH']
tape=[o for o in s.objects if o.name.startswith('35 · 肩缝')]
acc=[o for o in s.objects if o.name.startswith(('腰袢座','海蓝指环.','银边.R')) and not o.hide_render];obs=H+cloth+skin+acc+tape
for o in obs:
 for m in o.modifiers:
  if m.type=='SUBSURF':m.levels=m.render_levels
  m.show_viewport=m.show_render
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def evalmesh(o):
 ob=o.evaluated_get(dg);me=ob.to_mesh();X=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',X.ravel())
 F=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',F.ravel());W=np.array(ob.matrix_world)
 X=1000.*(X@W[:3,:3].T+W[:3,3]);ob.to_mesh_clear();return X,F,BVHTree.FromPolygons(X.tolist(),F.tolist(),all_triangles=True)
data={o:evalmesh(o)for o in obs}
def interact(A,B):
 res={}
 for a in A:
  x,t,tree=data[a]
  for b in B:
   if a==b:continue
   y,f,r=data[b];pairs=tree.overlap(r)
   if len(pairs):
    cent=x[t[np.unique(np.array(pairs)[:,0])]].mean(1)
    res[a.name+' / '+b.name]={'pairs':len(pairs),'bounds':np.round([cent.min(0),cent.max(0)],2).tolist()}
 return res
report={'file':hashlib.sha256(path.read_bytes()).hexdigest(),'hair_skin':interact(H,skin),'hair_cloth':interact(H,cloth),'clothes_skin':interact(cloth,skin),'hair_hair':interact(H,H),'names':[[o.name for o in a]for a in (H,skin,cloth)]}
report['tape_skin']=interact(tape,skin);report['tape_cloth_inc_joins']=interact(tape,cloth);report['metal_body']=interact(acc,skin)
report['metal_cloth']=interact(acc,cloth)
report['internal']={x:d['pairs']for x,d in interact(cloth,cloth).items() if x.split(' / ')[0]<x.split(' / ')[1]}
for z in ['hair_skin','hair_hair','hair_cloth','clothes_skin','metal_body']:print(z,str(report[z])[:420])
info={}
for o,(X,F,tr)in data.items():
 if o in acc or o in skin or o in H:continue
 _,idx=np.unique(np.round(X,4),axis=0,return_inverse=True);idx=idx.reshape(-1)
 xs=[(i,j) for i,j in tr.overlap(tr) if i<j and not np.isin(idx[F[i]],idx[F[j]]).any()]
 info[o.name]=len(xs)
report['self_pairs']=info;print('self', {n:i for n,i in info.items() if i})
def P(name):
 ob=s.objects[name];e=ob.evaluated_get(dg);m=e.to_mesh();X=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',X.ravel());F=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',F.ravel())
 W=np.array(e.matrix_world);X=1000.*(X@W[:3,:3].T+W[:3,3]);e.to_mesh_clear();return X,F
if args[1]!='base':
 R={}
 for ob in obs:
  X,F=data[ob][:2];R[ob.name]=X;R[ob.name+'_F']=F
 np.savez(v/(args[1]+'.npz'),**R)

(v/(args[1]+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')