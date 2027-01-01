"""Reference seated pelvis trajectory plus two-link solve in the sagittal plane.
Edits a local copy of the PMX source action. No body, shape, driver or target rig modification.
"""
import sys,json
from pathlib import Path
import bpy,numpy as np
from mathutils import Quaternion,Vector
R=Path(__file__).resolve().parents[1];P=R.parent
def references():
 a={}
 for k in 'DX':
  d=np.load(P/'V53.3/Temp'/('refs'+k+'.npz'))
  a[k]={f:p.astype('d')for f,p in zip(d['frames'],d['joints'])}
 return a
def armature(oo):return next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')
def point(arm,n):return np.array(arm.matrix_world@arm.pose.bones[n].head,'d')*1000.
def apply(sc,oo,src):
 if src.get('ref_seat539',False):return
 assert bpy.context.scene==sc
 arm=armature(oo)
 r=references();fst=sc.frame_current
 sc.frame_set(160)
 dz=np.mean([x[160][[10,19],2]for x in r.values()])-np.mean([point(arm,'DEF-Thigh_1.'+side)[2] for side in 'RL'])
 assert 53.1<dz<53.5,dz
 ad=src.animation_data
 copy=ad.action.copy();id0=ad.action_slot.identifier
 ad.action=copy;ad.action_slot=next(t for t in copy.slots if t.identifier==id0)
 copy.name='V53.9 / 小刻 · 对齐坐姿与足底'
 bag=copy.layers[0].strips[0].channelbag(ad.action_slot)
 curves={(c.data_path,c.array_index):c for c in bag.fcurves}
 temp={}
 def store(f,p,key,v):
  path=p.path_from_id(key)
  for i,y in enumerate(v):
   c=curves[path,i]
   assert c.keyframe_points[f].co.x==f
   temp.setdefault(c,[]).append((f,y))
 root=src.pose.bones['全ての親']
 wm=src.matrix_world.to_3x3().inverted()
 # Use the same sagittal translations as the two project references and the existing ankle trajectory.
 for f in range(151,170):
  sc.frame_set(f)
  t=1.-abs(f-160)*.1
  h=dz*t*t*(3.-2.*t)
  shift=root.bone.matrix_local.to_3x3().inverted()@wm@Vector((0,0,h*.001))
  assert not root.parent
  store(f,root,'location',root.location+shift)
  for side,z in zip('RL','右左'):
   hip,knee,ankle=np.array([point(arm,'DEF-'+n+'.'+side)[1:] for n in ('Thigh_1','Knee_1','Foot')])
   L0,L1=np.linalg.norm(knee-hip),np.linalg.norm(ankle-knee)
   target=hip+[0.,h]
   axis=ankle-target;d=np.linalg.norm(axis);axis/=d
   a=(L0**2-L1**2+d**2)/(2*d)
   height=np.sqrt(max(0.,L0**2-a**2))
   K=target+axis*a+np.array([axis[1],-axis[0]])*height
   def theta(j):return float(np.arctan2(-j[0],-j[1]))
   da=theta(knee-hip)-theta(K-target)
   db=theta(ankle-knee)-theta(ankle-K)
   for name,dt in [('足',da),('ひざ',db-da),('足首',-db)]:
    p=src.pose.bones[z+name]
    # Global X correction conjugated into each PMX rest frame, with parent contribution removed.
    axis=(src.matrix_world@p.matrix).to_quaternion().inverted()@Vector((1,0,0))
    q=p.rotation_quaternion.copy()
    store(f,p,'rotation_quaternion',q@Quaternion(axis,dt))
 for c,values in temp.items():
  for f,y in values:c.keyframe_points[f].co.y=y
  c.update()
 src['ref_seat539']=True;src['seat_hip_lift_mm']=float(dz)
 sc.frame_set(fst);bpy.context.view_layer.update()
 print('pose539',round(dz,5),len(temp),flush=True)

def inspect(sc,oo,src,path):
 sys.path.insert(0,str(P/'V53.8/Tools'))
 from ctx538 import std,parts,checks,tree,selfcheck,hits,activate
 arm=armature(oo)
 r=references()
 src_names=['上半身','上半身1','上半身2','首','頭']+[s+p for s in '右左' for p in ['肩','腕','ひじ','手首','中指１','足D','ひざD','足首D','つま先']]
 names=['DEF-'+n for n in ['Spine','RibCage','Chest','Neck','Head']+[n+'.'+s for s in 'RL' for n in ['Shoulder','UpperArm_1','Forearm_1','Wrist','Finger_Middle1','Thigh_1','Knee_1','Foot','Toes']]]
 cache=np.load(P/'V53.8/Temp/W1_bones.npz')
 orig=cache['heads'][:,[list(cache['names']).index(n)for n in names]]
 def summary(a):
  x=np.array(a);d=np.diff(x[[19,20,21,22]],axis=0)
  alpha=np.degrees(np.arctan2(-d[:,1],-d[:,2]))
  return dict(hipZ=float(x[19,2]),kneeZ=float(x[20,2]),ankleZ=float(x[21,2]),hip_minus_knee=float(x[19,2]-x[20,2]),thigh_pitch=float(90-alpha[0]),shin_pitch=float(alpha[1]),knee_flexion=float(alpha[0]-alpha[1]),thigh_length=float(np.linalg.norm(d[0])),shin_length=float(np.linalg.norm(d[1])))
 frames={}
 for f in sorted(set(list(r['X'])+list(range(149,172)))):
  activate(sc,f)
  limb=np.array([point(arm,n)for n in names])
  source=np.array([point(src,n)for n in src_names])
  row=dict(edited=summary(limb),original=summary(orig[f]),ankle_shift_mm=np.linalg.norm(limb[[12,21]]-orig[f,[12,21]],axis=1).tolist(),source_delta_mm=np.linalg.norm(limb-source,axis=1).tolist(),ref={})
  if f in r['X']:
   for j in r:
    goal=r[j][f]
    row['ref'][j]=dict(reference=summary(goal),original_delta_mm=np.linalg.norm(orig[f]-goal,axis=1).tolist(),edited_delta_mm=np.linalg.norm(limb-goal,axis=1).tolist(),reference_joints=goal.tolist())
  row.update(joints=limb.tolist(),original_joints=orig[f].tolist(),source_joints=source.tolist())
  if f>=149 or f==0:
   dg=bpy.context.evaluated_depsgraph_get()
   obs=parts(oo,dg,std+' 0972 0959 0960 0961 0963 0958 0954 0000'.split())
   err,tri,log=checks(obs,True)
   casc=parts(oo,dg,['Cascade']);c=tree(*casc['Cascade'])
   err.update(Cascade_Dress=len(hits(c,tri['Dress'])),Cascade_0940=len(hits(c,tri['0940'])),Cascade=len(selfcheck(c,casc['Cascade'][1])))
   row['hits']={k:v for k,v in err.items()if v>0};row['details']=log
   row['sole']={k:float(pair[0][:,2].min())for k,pair in parts(oo,dg,['0962','0964']).items()}
   print(f,'sole',row['sole'],'hits',row['hits'],log[:3],flush=True)
  frames[str(f)]=row
 Path(path).write_text(json.dumps(dict(names=names,source_names=src_names,data=frames),indent=1,ensure_ascii=False),'utf8')
 return frames
if __name__=='__main__':
 sys.path.insert(0,str(P/'V53.8/Tools'))
 from ctx538 import begin,p8
 sc,oo,src=begin(p8,'W1')
 apply(sc,oo,src)
 inspect(sc,oo,src,R/'Audit/pose539.json')
