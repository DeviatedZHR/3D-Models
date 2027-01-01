from pathlib import Path
import sys,bpy,numpy as np,json,math
from mathutils import Matrix
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from survey import src,jwrite
def probe(k):
 bpy.ops.wm.open_mainfile(filepath=str(src[k]),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1)
 r=max((o for o in s.objects if o.type=='ARMATURE'),key=lambda t:len(t.pose.bones))
 objs=[o for o in s.objects if o.type=='MESH'and o.name.endswith('lod0')and o.name.startswith('S_actor')]
 targets=['DEF-Shoulder.L','DEF-UpperArm_1.L','DEF-Forearm_1.L','DEF-Wrist.L','DEF-Finger_Index1.L','DEF-Head']
 def snap():
  bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get()
  h={}
  for o in objs:
   a=o.evaluated_get(dg);arr=np.empty(len(a.data.vertices)*3,'f');a.data.vertices.foreach_get('co',arr)
   w=np.array(a.matrix_world)
   h[o.name]=1e3*(arr.reshape(-1,3)@w[:3,:3].T+w[:3,3])
  h['artic']=np.array([(r.matrix_world@r.pose.bones[j].head)[:]for j in targets])*1e3
  return h
 def cmp(a,b):
  out={}
  for n,q in a.items():
   if len(b[n])!=len(q)or not len(q):out[n]=None;continue
   d=np.linalg.norm(q-b[n],axis=1);out[n]=[len(d),int((d>.1).sum()),round(float(d.max()),4),round(float(d.mean()),4)] if n!='artic' else d.round(5).tolist()
  return out
 G={};out={'bone_head_order':targets,'tests':{},'anchors':G}
 for z in r.pose.bones:
  if not z.name.startswith('P-'):continue
  for c in z.constraints:
   if c.type=='ARMATURE':
    G[z.name]=[(t.subtarget,float(t.weight))for t in c.targets]
 tests=[('IK-Wrist.L',0,(0,0,.17),'X'),('IK-Wrist.L',55,(0,0,0),'Y'),('FK-Finger_Index1.L',28,(0,0,0),'X'),('FK-Forearm.L',35,(0,0,0),'X')]
 if k=='P':seq=['hair_base_Front_b_01_jnt_ctrl','hair_base_Back_b_01_jnt_ctrl','clothes_spring_c_01_jnt_ctrl.L','clothes_ribbon_c_01_jnt_ctrl.R']
 else:seq=['hair_b_01_jnt.L','hair_j_01_jnt.L','clothes_pifeng_M_a_0_jnt','clothes_pifeng_M_a_3_jnt']
 tests +=[(n,9,(0,0,0),'X')for n in seq]
 baseline=snap()
 for t,ang,tr,ax in tests:
  if t not in r.pose.bones:continue
  b=r.pose.bones[t];B=b.matrix_basis.copy();loc=b.location.copy();mode=b.rotation_mode;rot=b.rotation_quaternion.copy()if mode=='QUATERNION'else b.rotation_euler.copy()
  b.matrix_basis=Matrix.Translation(tr)@B@Matrix.Rotation(math.radians(ang),4,ax);r.update_tag()
  q=cmp(baseline,snap());b.matrix_basis=B
  if mode=='QUATERNION':b.rotation_quaternion=rot
  else:b.rotation_euler=rot
  b.location=loc;r.update_tag()
  ret=cmp(baseline,snap())
  out['tests'][t+'#'+str(ang)]=dict(delta=q,return_error=ret)
 jwrite('poke'+k,out)
for k in 'PF':probe(k)
