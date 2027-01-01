"""Evaluate X1 in Blender, with actual eye morph tangents in object order."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
assert mode=='read'
obs=sorted([o for o in s.objects if o.type=='MESH' and not o.hide_render],key=lambda o:o.name)
def xyz(o):
 ob=evaluate(o);v=np.empty((len(ob.data.vertices),3),'f')
 ob.data.vertices.foreach_get('co',v.ravel())
 M=np.array(ob.matrix_world,dtype='f')
 return v@M[:3,:3].T+M[:3,3]
p=base/'Temp'
meta=json.loads((base/('Audit/build-'+tag+'.json')).read_bytes())
assert meta['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
rest=np.load(p/('surface-'+tag+'.npz'))['rest']
sample(354)
assert np.allclose(np.concatenate([xyz(o)for o in obs]),rest,atol=1e-6)
offset=0;parts=[];weight=np.zeros(len(rest),'f')
for o in obs:
 end=offset+len(evaluate(o).data.vertices)
 pid=o.name.split(' / ')[-1].split('.')[0]
 if '0009'<=pid<='0558' or pid=='F1':
  weight[offset:end]=1.
  if pid=='0009':
   t=np.clip((rest[offset:end,2]-1.404)/.059,0,1)
   weight[offset:end]=t*t*(3-2*t)
 parts.append([o.name,offset,end,float(weight[offset:end].mean()),float(rest[offset:end,2].min()),float(rest[offset:end,2].max())])
 offset=end
assert offset==len(rest)
print('bones',[b.name for b in ks.pose.bones if 'Head'in b.name],flush=True)
eye=np.zeros((2,len(rest),3),'f')
for code in ('0010','0012','0422','0423'):
 o=obj(code);keys0=o.data.shape_keys.key_blocks
 _,i,j,*_=parts[obs.index(o)]
 for nm in ('LookUp','LookDown','LookLeft','LookRight'):
  if nm in keys0:keys0[nm].value=0
 update();v0=xyz(o)
 for ii,nm in enumerate(('LookRight','LookUp')):
  if nm in keys0:
   keys0[nm].value=1;update();eye[ii,i:j]=xyz(o)-v0
   keys0[nm].value=0;update()
print('morph range',np.abs(eye).max(axis=1),flush=True)
assert np.abs(eye).max()>.0001
out=np.lib.format.open_memmap(p/('xyz-'+tag+'.npy'),mode='w+',dtype='f',shape=(384,len(rest),3))
heads=[];blink=[]
for i in range(len(out)):
 sample(first+i)
 rig=evaluate(ks);b=rig.pose.bones['DEF-Head']
 H=rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()
 heads.append(list(H@b.bone.head_local)+list(H.to_euler('XYZ')))
 blink.append(float(obj('0010').data.shape_keys.key_blocks['Blink'].value))
 out[i]=np.concatenate([xyz(o) for o in obs])
 if i%64==0:print('sample',i,heads[-1],blink[-1],flush=True)
out.flush()
np.savez(p/('extra-'+tag+'.npz'),eye=eye,head=heads,blink=blink,weight=weight)
(p/('parts-'+tag+'.json')).write_text(json.dumps(parts,ensure_ascii=False,indent=1),'utf8')
