from pathlib import Path
import bpy,numpy as np,json,time,sys
p=Path(__file__).resolve().parent;start=time.monotonic()
args=sys.argv[sys.argv.index('--')+1:]
for tag in 'BC':
 if tag=='B':bpy.ops.wm.open_mainfile(filepath=str(p.parent/'fit.blend'),load_ui=False,use_scripts=False)
 else:
  bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=24
  bpy.ops.import_scene.fbx(filepath=str((p.parent/'unity/Full.fbx').resolve()),use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
  o=bpy.context.scene.objects["Keystone"]
  bpy.context.view_layer.objects.active=o
  bpy.ops.object.mode_set(mode="EDIT")
  print("connected",[b.name for b in o.data.edit_bones if b.use_connect],flush=True)
  for b in o.data.edit_bones:b.use_connect=False
  bpy.ops.object.mode_set(mode="OBJECT")
 s=bpy.context.scene;s.frame_set(701)
 dg=bpy.context.evaluated_depsgraph_get()
 obs=sorted((o for o in s.objects if o.name.startswith('Game_')),key=lambda o:o.name)
 J=['DEF-'+n+'.'+a for n in ('Thigh_1','Thigh_2','Knee_1','Knee_2','Foot','UpperArm_1','UpperArm_2','Forearm_1','Forearm_2','Wrist')for a in 'LR']
 R=s.objects['Keystone'];V=[len(o.data.vertices) for o in obs];N=np.cumsum([0]+V);X=np.empty((sum(V),3),'f')
 if tag=='B':
  data=np.empty((576,len(X),3),'f')
  bones=[]
  objs=[o.name for o in obs];print('mesh',N[-1],flush=True)
 else:assert [o.name for o in obs]==objs
 doc={'id':objs,'nv':V,'joints':J,'frames':{}}
 for i in range(576):
  s.frame_set(701+i)
  for j,o in enumerate(obs):
   e=o.evaluated_get(dg);x=X[N[j]:N[j+1]];e.data.vertices.foreach_get('co',x.ravel())
   w=np.asarray(e.matrix_world);x[:]=x@w[:3,:3].T+w[:3,3]
  b=np.array([R.matrix_world@R.pose.bones[q].matrix for q in J])
  if tag=='B':data[i]=X;bones.append(b)
  else:
   dist=np.linalg.norm(X-data[i],axis=1)*1000
   delta=np.linalg.norm(b[:,:3,3]-bones[i][:,:3,3],axis=1)*1000
   maxs=np.maximum.reduceat(dist,N[:-1])
   doc['frames'][701+i]={'max':maxs.round(5).tolist(),'mean':float(dist.mean()),'peak':float(dist.max()),'id':int(np.argmax(dist)-N[np.argmax(maxs)]),'bone':delta.round(5).tolist(),'scaleB':np.linalg.norm(bones[i][:,:3,:3],axis=1).round(6).tolist(),'scaleC':np.linalg.norm(b[:,:3,:3],axis=1).round(6).tolist()}
  if i%150==0:print(tag,i,round(time.monotonic()-start,2),flush=True)
 if tag=='C':
  print('peak',sorted([(z['peak'],k,objs[np.argmax(z['max'])]) for k,z in doc['frames'].items()],reverse=True)[:10],flush=True)
  (p/'pointclean.json').write_text(json.dumps(doc,separators=(',',':')),'utf8')

