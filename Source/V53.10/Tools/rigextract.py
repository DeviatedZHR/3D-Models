import sys,os,pathlib,json,hashlib
import numpy as np,bpy
R=pathlib.Path(__file__).resolve().parents[1];P=R.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(P/'V53.9/Tools')]
from base539 import begin,p9,activate,C
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
path=pathlib.Path(args[0]).resolve() if args else p9
tag=args[1] if args else 'W2'
sc,oo,src=begin(path,tag)
arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')

from mathutils import Quaternion,Vector,Matrix
mp=json.loads(src['body_map537'])
assert len(mp)==56
def angles(a,b):
 m=np.swapaxes(a,-1,-2)@b
 return np.rad2deg(np.arctan2(np.linalg.norm(m-np.swapaxes(m,-1,-2),axis=(-1,-2))/np.sqrt(2),np.trace(m,axis1=-1,axis2=-2)-1))
def mat(b):return np.array(b.matrix.to_quaternion().to_matrix(),float)
def xyz(o):
 m=o.evaluated_get(C.evaluated_depsgraph_get()).data
 p=np.empty((len(m.vertices),3),'f')
 m.vertices.foreach_get('co',p.ravel());return p.astype(float)*1000.
def wt(o,ev=False):
 mats=o.evaluated_get(C.evaluated_depsgraph_get()).data if ev else o.data
 W=np.zeros((len(mats.vertices),len(o.vertex_groups)),'f')
 for v in mats.vertices:
  for g in v.groups:
   W[v.index,g.group]=g.weight
 return W
alln=list(arm.data.bones.keys());dst=arm.pose.bones;s=src.pose.bones
skeys={b.name for b in src.data.bones if b.use_deform}
body=oo['0972']
# Keep all 12003 control vertices for measurement, including hidden ones inside shoes.
for m in body.modifiers:
 if m.type=='MASK':m.show_viewport=False
C.view_layer.update()
parts={}
for n,o in oo.items():
 mods=[m for m in o.modifiers if m.type=='ARMATURE' and m.show_viewport]
 if not mods:continue
 w=wt(o); names=list(o.vertex_groups.keys())
 pri=np.array([j in alln and arm.data.bones[j].use_deform for j in names],bool);z=w[:,pri];tot=z.sum(1)
 parts[n]=dict(points=len(tot),unweighted=int(sum(tot<=1e-7)),max_deviation=float(np.max(abs(tot-1))),over4=int(sum((z>1e-5).sum(1)>4)),peak=int((z>1e-5).sum(1).max()),modifiers=[[m.vertex_group,m.use_multi_modifier,m.use_deform_preserve_volume]for m in mods],weights={j:round(float(u),4) for j,u in zip(names,w.sum(0)) if u and j in alln})
ss={b.name:dict(head=list(b.head_local*1000),tail=list(b.tail_local*1000),parent=b.parent.name if b.parent else None,axis=np.array(b.matrix_local)[:3,:3].tolist(),index=b.get('pmx_index'),deform=b.use_deform,local=list(b.get('pmx_local_x',[])),fixed=list(b.get('pmx_axis',[])))for b in src.data.bones if 'pmx_index' in b}
dd={b.name:dict(head=list(b.head_local*1000),tail=list(b.tail_local*1000),parent=b.parent.name if b.parent else None,axis=np.array(b.matrix_local)[:3,:3].tolist(),deform=b.use_deform,constraints=[[c.type,getattr(c,'subtarget',''),c.influence]for c in dst[b.name].constraints]) for b in arm.data.bones}
print('src keys',skeys,'body mods',parts['0972']['modifiers'],flush=True)
m=list(mp);sn=list(mp.values())
frames=[0,1,13,25,37,85,120,130,140,150,160,163,171]
p=[];heads=[];tips=[];source=[];rot=[];drive=[];full=[];mask=[]
for f in frames:
 activate(sc,f)
 p.append(xyz(body));heads.append(np.array([dst[j].head for j in m])*1000);tips.append(np.array([dst[j].tail for j in m])*1000)
 source.append(np.array([s[j].head for j in sn])*1000);rot.append([mat(dst[j])for j in m]);drive.append([mat(s['RT537.'+j])for j in m])
 full.append([t.matrix_basis.to_quaternion().angle for t in dst])
 v=wt(body,True)
 mask.append(np.stack([v[:,body.vertex_groups[mm.vertex_group].index]for mm in body.modifiers if mm.type=='ARMATURE' and mm.vertex_group]))
def probe():
 activate(sc,171)
 base=xyz(body);rows=[]
 for name,ssn in mp.items():
  srcname=ssn[:-1] if ssn.endswith('D') else ssn
  sb=s[srcname];tb=dst[name];q=sb.rotation_quaternion.copy();q0=mat(sb);p0=mat(tb);h0=np.array(tb.head)
  ax=1 if 'Shoulder'in name or 'UpperArm_1' in name else 0
  axis=np.eye(3)[ax] if '_2.' not in name else q0[:,1]
  cmd=Quaternion(Vector(axis),np.deg2rad(5.))
  sb.rotation_quaternion=q@Quaternion(Vector(q0.T@axis),np.deg2rad(5.));C.view_layer.update()
  disp=np.linalg.norm(xyz(body)-base,axis=1)
  row=dict(source=srcname,angle_error_deg=float(angles(mat(tb)@p0.T,np.array(cmd.to_matrix()))),source_error_deg=float(angles(mat(sb)@q0.T,np.array(cmd.to_matrix()))),pivot_shift_mm=float(np.linalg.norm(np.array(tb.head)-h0)*1000),skin_peak_mm=float(disp.max()),vertices_over01=int((disp>.1).sum()))
  sb.rotation_quaternion=q;C.view_layer.update();row.update(restore_mm=float(np.linalg.norm(xyz(body)-base,axis=1).max()))
  rows.append(row)
 return rows
probes=probe()
out=R/'Temp'/('rig'+tag)
out.with_suffix('.json').write_text(json.dumps(dict(sha=hashlib.sha256(path.read_bytes()).hexdigest(),source_sha=src['sha256'],mapping=mp,parts=parts,src=ss,arm=dd,probe=probes),ensure_ascii=False,indent=1),'utf8')
np.savez(out.with_suffix('.npz'),p=p,frames=frames,head=heads,tail=tips,source=source,rot=rot,drive=drive,full=full,mask=mask,gn=list(body.vertex_groups.keys()),W=wt(body),faces=[list(t.vertices)for t in body.data.polygons if len(t.vertices)==3])
print(tag,'pose',np.max(angles(np.array(rot),np.array(drive))), 'probe errors',[(n,k['angle_error_deg'],k['skin_peak_mm'])for n,k in zip(mp,probes)if k['angle_error_deg']>.005 or k['skin_peak_mm']<.01],flush=True)

