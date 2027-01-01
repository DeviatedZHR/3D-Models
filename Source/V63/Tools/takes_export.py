"""Blender 5.3.1 background: -P V63/Tools/takes_export.py -- raise guide squat bow [audit].
Never saves the project. Exports direct X2 geometry after static posture adaptation only."""
import sys,bpy,hashlib,json
from pathlib import Path
here=Path(__file__).resolve().parents[1]
project=here.parent;old=project/'V62/Tools';v58=project/'V58/Tools'
wanted=sys.argv[sys.argv.index('--')+1:]
audit='audit' in wanted
if audit:wanted.remove('audit')
if not wanted:wanted=['raise','guide','squat','bow']
sys.argv=['probe','--','X2','0','read']
__file__=str(old/'base.py')
exec((old/'base.py').read_text('utf8'))
exec(tool('mesh'))
origin=hashlib.sha256(path.read_bytes()).hexdigest()
assert origin=='5449c747567b60cb1260b7f2ae2a211f12498e710b795994d71c8712c3200bd3'
exec((here/'Tools/takesPose.py').read_text('utf8'))
exec((v58/'sitting.py').read_text('utf8'))
module=(v58/'takes.py').read_text('utf8')
module=module.replace("base/'Tools'/'rig.npz'","v58/'rig.npz'").replace("base/'Tools'/(kind+'.npz')","here/'Temp'/('takes-'+kind+'.npz')").replace("kind.startswith('probeArms')","kind!='squat'")
exec(module)
temp=here/'Temp';ledger=here/'Audit'
manifest=json.loads((ledger/'takes-sources.json').read_bytes())
for key in wanted:assert manifest[key]['retarget_sha256']==hashlib.sha256((temp/('takes-'+key+'.npz')).read_bytes()).hexdigest()
first=6200
sample(354)
obs=sorted([o for o in s.objects if o.type=='MESH' and not o.hide_render],key=lambda o:o.name)
def sample_v(o):
 ob=evaluate(o);v=np.empty((len(ob.data.vertices),3),'f')
 ob.data.vertices.foreach_get('co',v.ravel())
 M=np.array(ob.matrix_world,dtype='f')
 return v@M[:3,:3].T+M[:3,3]
rest=np.load(base/'Temp/surface-X1.npz')['rest']
assert np.allclose(np.concatenate([sample_v(o)for o in obs]),rest,atol=1e-6)
order,_=perform(wanted)
print(order,flush=True)
for take,key in zip(order,wanted):
 lo=take['start'];n=take['end']-lo+1
 row=manifest[key].copy();assert row['frames']==n
 row.update(first=lo,model=path.name,model_hash=origin,pose=install_pose63(lo,n))
 print(key,'static pose',row['pose']['ribbons'],flush=True)
 if audit:continue
 out=temp/('takes-'+key+'.npy')
 xyz=np.lib.format.open_memmap(out,mode='w+',dtype='f',shape=(n,108102,3))
 head=[];blink=[];eyes=[];shoes=[]
 for i in range(n):
  sample(lo+i);rig=evaluate(ks);b=rig.pose.bones['DEF-Head']
  H=rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()
  head.append(list(H@b.bone.head_local)+list(H.to_euler('XYZ')))
  block=obj('0010').data.shape_keys.key_blocks
  blink.append(float(block['Blink'].value))
  eyes.append([float(block['LookRight'].value-block['LookLeft'].value),float(block['LookUp'].value-block['LookDown'].value)])
  xyz[i]=np.concatenate([sample_v(o)for o in obs])
  shoes.append([float(sample_v(obj(k))[:,2].min())for k in ('0962','0964')])
  if i%32==0:print('capture',key,i,flush=True)
 xyz.flush()
 use=np.unique(np.load(base/'Temp/surface-X1.npz')['src'])
 assert np.isfinite(xyz).all()
 bounds=np.array([[p[use].min(axis=0),p[use].max(axis=0)]for p in xyz])
 row.update(head=head,eyes=eyes,blink=blink,shoes_mm=(np.array(shoes)*1000).round(5).tolist(),bounds=bounds.tolist())
 del xyz
 row.update(sample_hash=hashlib.sha256(out.read_bytes()).hexdigest())
 (temp/('takes-'+key+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=1),'utf8')
 print('ready',key,'bbox',bounds[:,0].min(axis=0),bounds[:,1].max(axis=0),'soles mm',np.round(np.min(shoes,axis=0)*1000,3),np.round(np.max(shoes,axis=0)*1000,3),flush=True)
if audit:
 cuts=[x['start']for x in order]
 joined='_'.join(wanted)
 sys.argv=['probe','--',str(path),joined,str(first),str(order[-1]['end']),'1',*map(str,cuts)]
 qc=tool('check56').replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass').replace("'check-'+tag","'takes-check-'+tag")
 ns={'__file__':str(here/'Tools/takes_check.py'),'__name__':'trial'}
 exec(qc,ns)
 sample(354)
 rib=tool('ribcheck').split('from mathutils.bvhtree')[1]
 rib='from mathutils.bvhtree'+rib
 rib=rib.replace('nclip=384','nclip='+str(order[-1]['end']-first+1)).replace("base/'Audit'/('ribcheck-'","here/'Audit'/('takes-ribcheck-'").replace("tag+'.json'","joined+'.json'")
 exec(rib,globals().copy())
assert origin==hashlib.sha256(path.read_bytes()).hexdigest()
