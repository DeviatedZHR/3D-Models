from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
belts='0001 0002 0003 0004 0005 0006 0007 0008 0610 0611 0727 0728'.split()
if 'post' in args:exec(tool('belt60'));print(install_belt60())
for f in [354,4461,4507,4593,4738]:
 sample(f)
 rig=evaluate(ks);b=rig.pose.bones['DEF-Spine']
 B=rig.matrix_world@b.matrix@b.bone.matrix_local.inverted();inv=B.inverted()
 def load(k):
  o=evaluate(obj(k));v,t=surface(k);W=np.array(inv@o.matrix_world)
  return v@W[:3,:3].T+W[:3,3],t
 vs,t=load('0940')
 tr=bvh(vs,t)
 print(f,'spine',np.round(np.array(B)[:3,1],3),flush=True)
 for k in belts:
  v,t=load(k);vals=[]
  for p in v:
   hit=tr.ray_cast((p[0],.17,p[2]),(0.,-1.,0.),.152)
   vals.append((1000*(p[1]-hit[0][1])) if hit[0] else np.nan)
  if f==4461:
   print(k,len(v),np.round(v.min(0)*1e3,1),np.round(v.max(0)*1e3,1),np.round(np.nanpercentile(vals,[0,20,80,100]),2),'missing',sum(np.isnan(vals)),len(bvh(v,t).overlap(tr)))
   if k in ['0001','0002','0007','0610']:
    print('POINTS',np.round(np.column_stack([v*1000,vals])[::max(1,len(v)//7)],1).tolist())
    print('WORLD',np.round(np.array(obj(k).matrix_world),2).tolist())
  elif f!=354:print(k,np.round(np.nanpercentile(vals,[0,50,100]),2),'hits',len(bvh(v,t).overlap(tr)))
