import bpy,json,numpy as np,sys,csv,collections,re
from pathlib import Path
p=Path(__file__).resolve().parent
data=json.loads((p/'survey.json').read_text('utf8'));ids=list(map(int,json.loads((p/'mesh.json').read_text())))
W=np.load(p/'rest.npz');M=np.load(p/'motion.npz')
bn=W['bones'].tolist();D=M['mat']@np.linalg.inv(W['mat'])
res={};rows=[];errs=[]
for v in ['39.5','39.6','40']:
 f=next(p.parents[1].glob('*-V'+v+'-*.blend')) if v!='40'else p/'fix/master.blend'
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=next(x for x in bpy.data.scenes if x.name.startswith('01'));bpy.context.window.scene=s
 r=s.objects['RIG_FEMEND'];fk=[r.pose.bones['DEF-'+a]for a in ['Wrist.L','Wrist.R','UpperArm_1.L','UpperArm_1.R','Spine','Neck','Foot.L','Foot.R']]
 joints={}
 for t in [719,725,740,750,765,844,915,928,1000,1058,1065,1084,1112,1192]:
  s.frame_set(t);joints[t]=[list((r.matrix_world@b.matrix).translation)for b in fk]
 s.frame_set(1)
 pieces=[o for o in s.objects if not o.hide_render and o.type in ['MESH','CURVE']and not o.name.startswith(('WGT','38 · '))]
 res[v]=dict(name=f.name,mb=f.stat().st_size,probes=joints,images={im.name:[*im.size,len(im.packed_file.data)]for im in bpy.data.images if im.packed_file},rigs={o.name:len(o.data.bones) for o in s.objects if o.type=='ARMATURE'},mats=len(set(a.material.name for o in pieces for a in o.material_slots if a.material)),keys=sum(len(o.data.shape_keys.key_blocks)-1 for o in pieces if o.data.shape_keys))
 if v!='39.6':continue
 for i in ids:
  o=s.objects[data[i]['n']];k=o.data.shape_keys
  if k:
   ad=k.animation_data;paths=set()
   if ad:
    paths.update(d.data_path for d in ad.drivers)
    if ad.action:
     ch=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
     if ch:paths.update(fc.data_path for fc in ch.fcurves)
   for key in list(k.key_blocks)[1:]:
    nm=key.name;driven=key.path_from_id('value')in paths
    if not driven:cat='静态造型' if abs(key.value)>.000001 else '未激活候选'
    elif i in (10,12,422,423):cat='面部与口型'
    elif 'XPBD'in nm or '应变'in nm or '约束'in nm or '受力'in nm or '限压'in nm or '衣压'in nm or re.search(r'\d{4}$',nm):cat='片段缓存'
    elif '髋屈'in nm or '肘'in nm or '腕'in nm or '关节'in nm:cat='关节修正'
    elif i in (538,539) or '随动'in nm or '裙摆'in nm or '侧弯'in nm or '前后弯'in nm:cat='发衣动态'
    else:cat='服装修正'
    rows.append([i,o.name,nm,cat,int(driven),round(key.value,5)])
 res[v]['categories']=dict(collections.Counter(q[3]for q in rows))
with (p/'unity'/'SourceShapes.csv').open('w',newline='',encoding='utf-8-sig')as h:
 w=csv.writer(h);w.writerow(['mesh','object','source_key','first_pass','driver_or_action','frame1']);w.writerows(rows)
for v in ['39.5','40']:
 res[v]['maxJointDeltaFromE']=float(max(np.linalg.norm(np.array(x)-res['39.6']['probes'][t],axis=1).max()*1000 for t,x in res[v]['probes'].items()))
(p/'source.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),'utf8')
exec((p/'sample.py').read_text('utf8').split('bones=set()')[0])
for k,rec in json.loads((p/'rec.json').read_text()).items():
 if not rec[4]:continue
 o=src(int(k));e=o.evaluated_get(dg);m=e.data
 idx=[];delta=[]
 for j,x in enumerate(m.vertices):
  z=np.zeros(len(bn))
  for g in x.groups:
   nm=o.vertex_groups[g.group].name
   if nm in bn and g.weight>1.e-6:z[bn.index(nm)]=g.weight
  if np.count_nonzero(z)>4:
   z/=z.sum();z[W['i'+k][j]]-=W['w'+k][j];idx.append(j);delta.append(z)
 a=np.einsum('ij,tjkl->tikl',np.array(delta),D[:,:,:3,:],optimize=True)
 err=np.linalg.norm((a[...,:3]@W['x'+k][None,idx,:,None])[...,0]+a[...,3],axis=-1)*1000
 errs.append([k,len(idx),float(err.mean()),float(np.percentile(err,95)),float(err.max())])
(p/'weights.json').write_text(json.dumps(errs));print(errs,flush=True)

