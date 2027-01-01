"""Actual Blender skinning, replay of independent FBX takes against V40 runtime F1301–1397 without main Fit curves."""
import bpy,sys,numpy as np, csv,json
from pathlib import Path
p=Path(__file__).resolve().parent;q=p/'Transient';u=p.parents[1]/'Project/Assets/Keystone/Source';q.mkdir(exist_ok=True)
ids=sorted(r['Game']for r in csv.DictReader((u/'Geometry.csv').open(encoding='utf-8-sig')))
focus={'hands':['0844','0848'],'sole':['0962','0964'],'cuff':['0941','0942'],'front':['0940','0944','0946'],'hair':['0538'],'body':['0849','0850']}
def cloud(objects,dg):
 out=[]
 for o in objects:
  m=o.evaluated_get(dg);V=np.empty((len(m.data.vertices),3),'f');m.data.vertices.foreach_get('co',V.ravel());M=np.array(m.matrix_world,dtype='f');out.append(V@M[:3,:3].T+M[:3,3])
 return np.vstack(out)
def err(a,b):
 d=np.linalg.norm(a-b,axis=1)*1000
 return dict(rms_mm=float(np.sqrt(np.mean(d*d))),peak_mm=float(d.max()),parts_mm={k:float(max(d[slices['Game_'+j]].max()for j in ix))for k,ix in focus.items()})
bpy.ops.wm.open_mainfile(filepath=str(next(p.parents[2].glob('*-V40-游戏运行版.blend'))),load_ui=False,use_scripts=False)
s=bpy.context.scene;ob=[s.objects[k]for k in ids];dg=bpy.context.evaluated_depsgraph_get()
I=np.cumsum([0]+[len(o.data.vertices)for o in ob]);slices={k:slice(a,b)for k,a,b in zip(ids,I,I[1:])}
frames=[1,*range(1301,1398)];ref={}
for f in frames:s.frame_set(f);ref[f]=cloud(ob,dg)
report={}
def importkey(n):
 bpy.ops.import_scene.fbx(filepath=str(u/(n+'.fbx')),use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
for label in ('HoldShuffle','HoldCloth'):
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.fps=24
 importkey('Keystone');r=s.objects['Keystone'];ob=[s.objects[k]for k in ids]
 s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get();report['F1']=err(cloud(ob,dg),ref[1])
 importkey(label);source,=[o for o in s.objects if o.type=='ARMATURE'and o!=r]
 a=r.animation_data_create();a.action=source.animation_data.action;a.action_slot=source.animation_data.action_slot
 dg=bpy.context.evaluated_depsgraph_get();rows={}
 for f in frames[1:]:
  s.frame_set(f);rows[f]=err(cloud(ob,dg),ref[f])
 report[label]=dict(samples=rows,peak_mm=max(d['peak_mm']for d in rows.values()),rms_mm=float(np.sqrt(np.mean([d['rms_mm']**2 for d in rows.values()]))))
 print(label,report[label]['peak_mm'],rows[1344],flush=True)
(p/'HoldCompare.json').write_text(json.dumps(report,indent=1),'utf8')
