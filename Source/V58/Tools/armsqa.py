"""Check the elevated hands against the evaluated hair and face, plus elbow angle and arm reach in world coordinates."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
for k in ('mesh','stance','sitting','takes','xpbd','rig_physics'):exec(tool(k))
sample(354)
order,clips=perform(args[3:])
physics(order,clips)
sample(354)
arm=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
skin=get('0972');m=evaluate(skin).data
group=[max(((g.weight,skin.vertex_groups[g.group].name)for g in v.groups if skin.vertex_groups[g.group].name.startswith('DEF-')),default=(0,'?'))[1] for v in m.vertices]
mask={lr:np.array([g.startswith(('DEF-Wrist','DEF-Finger'))and g.endswith('.'+lr) for g in group])for lr in ('L','R')}
p,t=surface('0972');th={lr:t[mask[lr][t].sum(1)>1] for lr in mask}
mon=['0938','0939','0940','0943']
ref={}
for n in mon:
 v,t=surface(n)
 edges=np.unique(np.sort(np.concatenate([t[:,[i,(i+1)%3]] for i in range(3)]),axis=1),axis=0)
 l=np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
 valid=l>.003
 ref[n]=(edges[valid],l[valid])
out=[]
head_names=['0538','0539','F1.SideLocks','0010','0009']
for f in range(first,order[-1]['end']+1,max(detail,1)):
 sample(f)
 p,t=surface('0972')
 tracked=arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
 heads={k:surface(k) for k in head_names}
 htop=max(v[:,2].max()for v,t in heads.values())
 frame=dict(f=f,top=float(htop*1000),stretch={})
 for code in mask:
  U,E,W=[np.asarray(tracked.matrix_world@tracked.pose.bones['DEF-'+k+'.'+code].head)for k in ('UpperArm_1','Forearm_1','Wrist')]
  tip=p[mask[code],2].max()
  hand=bvh(p,th[code]);hits={}
  for k,(v,t)in heads.items():
   h=hand.overlap(bvh(v,t))
   if h:hits[k]=len(h)
  frame[code]=dict(arm_deg=float(np.rad2deg(np.arccos((U[2]-E[2])/np.linalg.norm(E-U)))),tip_z_mm=float(1000*tip),wrist_z_mm=float(W[2]*1000),head_hits=hits)
 for n,(e,l) in ref.items():
  v,t=surface(n)
  scale=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)/l
  frame['stretch'][n]=[float(np.percentile(scale,99)),float(scale.max()),e[scale.argmax()].tolist()]
 out.append(frame)
 if f%16==0:print(f,flush=True)
(base/'Audit'/('armsQA-'+tag+'.json')).write_text(json.dumps(dict(order=order,frames=out),indent=1,ensure_ascii=False),'utf8')
