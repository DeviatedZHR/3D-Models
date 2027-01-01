import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from eval537 import *
import rig537
from mathutils import Quaternion
path=next((R7/'Blender').glob('*.blend'));bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
report=dict(hash=hashlib.sha256(path.read_bytes()).hexdigest(),base=hashlib.sha256(P6.read_bytes()).hexdigest(),scenes={},test={})
assert report['base']=='04ccf8e6fd4b4c40dbbce7106dadc86e7ed424b2f15fb7538a0634edcef53643'
assert len(B.scenes)==10
assert not list(B.libraries)
report['dependencies']=[t.filepath for t in B.images if t.source=='FILE' and t.users and not t.packed_file]
assert not report['dependencies']
for s in B.scenes:
 label=s['trial']
 assert s.frame_start==0 and s.frame_end==171
 oo=ids(s)
 report['scenes'][label]=dict(name=s.name,skin=len(oo['0972'].data.vertices),arms=[len(o.data.bones) for o in s.objects if o.type=='ARMATURE'])
 if label[0]=='G':continue
 n=oo['0940'];report['scenes'][label].update(coat=len(n.data.vertices),uv=[x.name for x in n.data.uv_layers],keys=len(n.data.shape_keys.key_blocks))
 assert all(len(m.data)==len(n.data.vertices) for m in n.data.shape_keys.key_blocks)
 if label[0]=='K':
  activate(s,0)
  src=next(o for o in s.objects if o.type=='ARMATURE' and len(o.data.bones)>700)
  assert sum('pmx_index'in b for b in src.data.bones)==777
  arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')
  assert len(arm.data.bones)==156
  assert all(arm.pose.bones[n].constraints[-1].target==src for n in rig537.mapping())
  def getp():return coords(oo['0972'],C.evaluated_depsgraph_get())
  v0=getp();j=src.pose.bones['左ひじ'];q=j.rotation_quaternion.copy();j.rotation_quaternion=q@Quaternion((1,0,0),.1);C.view_layer.update()
  v1=getp();j.rotation_quaternion=q;C.view_layer.update()
  u=k.lens(getp()-v0).max();v=k.lens(v0-v1).max()
  print(label,'Drive',float(v),float(u),flush=True)
  report['test'][label]=dict(delta=float(v),restore=float(u),custom_channels=int(arm.get('dedicated_fcurves537',0)),mapped=len(rig537.mapping()))
  assert v>5 and u<.002
 if label not in ['V0','V1']:continue
 val=w if label=='V0'else np.load(T7/'V1.npy',mmap_mode='r')
 err=[];meas=[];ii={n:np.flatnonzero(k.lab==n)for n in k.ids}
 for f in range(172):
  activate(s,f);dg=C.evaluated_depsgraph_get()
  dmax=0.
  for n in k.ids:
   if n=='0972':continue
   u=oo[n]
   p=indexed(u,dg)[0] if any(m.type=='WELD'for m in u.modifiers) else coords(u,dg)
   expect=val[f,ii[n]]if n!='0973' else val[f,scut:]
   dmax=max(dmax,float(k.lens(p-expect).max()))
  err.append(dmax)
  if f in [0,37,130,140,160,171]:
   r,tr,x=checks(parts(oo,dg,std+['0972','0959','0960','0961','0963','0958','0954','0000']),True)
   meas.append([f,x]);print(label,f,dmax,x,flush=True)
 report['scenes'][label].update(wear_max_error=max(err),check=meas)
(A7/'structure537.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
print('verified',flush=True)
