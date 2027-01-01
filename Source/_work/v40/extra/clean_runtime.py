from pathlib import Path
import json,numpy as np,bpy,sys,time,hashlib
from mathutils.bvhtree import BVHTree
t=time.monotonic();p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:];tag=args[0];isE=tag=='E'
src=Path(args[1]) if len(args)>1 else (next(p.parents[2].glob('*V39.6*.blend')) if isE else p.parent/'fit.blend')
if tag=='C':
 if len(args)<2:src=p.parent/'unity/Full.fbx'
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=24
 bpy.ops.import_scene.fbx(filepath=str(src.resolve()),use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
 o=bpy.context.scene.objects["Keystone"]
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.mode_set(mode="EDIT")
 print("connected",[b.name for b in o.data.edit_bones if b.use_connect],flush=True)
 for b in o.data.edit_bones:b.use_connect=False
 bpy.ops.object.mode_set(mode="OBJECT")
else:bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get();rig=s.objects['RIG_FEMEND' if isE else 'Keystone'];N=['Wrist.L','Wrist.R','Forearm_1.L','Forearm_1.R','Spine','Neck','Foot.L','Foot.R','UpperArm_1.L','UpperArm_1.R','Thigh_1.L','Thigh_1.R','Shoulder.L','Shoulder.R']
idx=[848,844,849,850,959,960,940,946,944,962,964,938,939,941,942]
S=json.loads((p.parent/'survey.json').read_text('utf8'))
O=[s.objects[S[i]['n'] if isE else f'Game_{i:04d}'] for i in idx]
def geo(o):
 b=o.evaluated_get(dg);x=np.empty((len(b.data.vertices),3),'f');b.data.vertices.foreach_get('co',x.ravel())
 m=np.array(b.matrix_world);return (x@m[:3,:3].T+m[:3,3])*1000
def tri(o):
 b=o.evaluated_get(dg);F=b.data.loop_triangles;x=np.empty((len(F),3),'i');F.foreach_get('vertices',x.ravel());return x
F=[tri(o)for o in O];fl=[x.tolist()for x in F]
def world(n):return np.array(rig.matrix_world@rig.pose.bones['DEF-'+n].matrix)
print('start',tag,[(o.name,len(f))for o,f in zip(O,F)],flush=True)
doc={'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'id':idx,'markers':N,'frames':{}};prev=None
for f in list(range(701,1277))+([]if isE or tag=='C' else list(range(1301,1398))):
 s.frame_set(f)
 W=np.stack([world(n)for n in N]);X=[geo(o)for o in O];C={};bb=[(x.min(0),x.max(0))for x in X]
 def tree(i):
  if i not in C:C[i]=BVHTree.FromPolygons(X[i].tolist(),fl[i],all_triangles=True)
  return C[i]
 def pair(i,j):
  if np.any(bb[i][0]>bb[j][1]) or np.any(bb[j][0]>bb[i][1]):return []
  return tree(i).overlap(tree(j))
 row={'J':(W[:,:3,3]*1000).round(5).tolist(),'shoe':[float(X[i][:,2].min())for i in [9,10]],'body':[],'palms':len(pair(0,1)),'pan':[],'z15':[],'long':[],'cuff':[]}
 for h in [0,1]:
  hits=[len(pair(h,j))for j in range(2,6)]
  row['body'].append(hits);pairs=[pair(h,j)for j in range(6,9)]
  row['pan'].append(list(map(len,pairs)));ids=[u[0]for a in pairs for u in a]
  z=(X[h][F[h][ids]]-W[h,:3,3]*1000)@W[h,:3,1]
  row['z15'].append([int((u>15).sum()) for u in [z.max(1),z.mean(1),z.min(1)]])
  if sum(hits):print('HIT',tag,f,h,hits,flush=True)
  row['long'].append(sum(len(pair(11+h,j))for j in range(6,9)))
  row['cuff'].append(sum(len(pair(13+h,j))for j in range(6,9)))
 doc['frames'][f]=row
 if f%50==0:print('progress',f,round(time.monotonic()-t,1),flush=True)
(p/('clean_'+tag+'.json')).write_text(json.dumps(doc,separators=(',',':')),'utf8')
print('done',tag,round(time.monotonic()-t,2),flush=True)
