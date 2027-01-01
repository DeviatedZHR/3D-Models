import bpy,sys,json,numpy as np,math
from pathlib import Path
p=Path(__file__).resolve().parent
clips=dict(Wave=[719,784],Bow=[813,883],Sit=[900,958],Seated=[965,1021],Rise=[1029,1075],Walk=[1092,1246],HoldShuffle=[1301,1397],HoldCloth=[1301,1397])
res={}
for nm,(f,g)in clips.items():
 F=np.load(p/('transfer.npz' if nm=='HoldCloth'else 'fit.npz'))
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.fps=24
 bpy.ops.import_scene.fbx(filepath=str(p/'unity'/(nm+'.fbx')),use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
 r=s.objects['Keystone'];act=r.animation_data.action;start,end=act.frame_range;assert [start,end]==[f,g]
 src=F['pose'][f-701:g-700]if f<1301 else F['hold']
 names=F['names'].tolist();bind=F['rest']
 bone=np.array([(r.matrix_world@r.data.bones[k].matrix_local)[:]for k in names])
 coords=[];root=[]
 for frame in range(f,g+1):
  s.frame_set(frame);coords.append([np.array(r.matrix_world@r.pose.bones[k].matrix) for k in names]);root.append(np.array((r.matrix_world@r.pose.bones['Root'].matrix).translation))
 D=np.array(coords)@np.linalg.inv(bone)@bind-src
 res[nm]={'start':f,'end':g,'bones':len(r.pose.bones),'rate':s.render.fps/s.render.fps_base,'bind_mm':float(np.max(np.linalg.norm(bind[:,:3,3]-bone[:,:3,3],axis=1))*1000),'motion_mm':float(np.max(np.linalg.norm(D[:,:,:3,3],axis=2))*1000),'rotation_matrix':float(abs(D[:,:,:3,:3]).max()),'root_xyz_m':(root[-1]-root[0]).tolist()}
 print('CLIP',nm,res[nm],flush=True)
(p/'clips.json').write_text(json.dumps(res,indent=1))

