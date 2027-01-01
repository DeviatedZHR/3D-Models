from pathlib import Path
root=Path(__file__).resolve().parent
exec((root.parents[1]/'v395'/'common.py').read_text())
s=load(root.parents[1]/'v395'/'approved.blend');r=s.objects['RIG_FEMEND'];B=r.pose.bones
O=[sel('手掌与前臂.'+h)for h in 'LR']+[sel('31 · '+n)for n in ['挂颈内裙','侧裙','钴蓝']]
dg=bpy.context.evaluated_depsgraph_get()
for k in ['orig','pilot','more']:
 if k=='pilot':runpy.run_path(str(root/'final.py'))['apply'](s,701,1276,root/'pilot.npz')
 if k=='more':
  q=np.load(root/'pilot.npz')['q']*0;q[:,:,6]=.13;runpy.run_path(str(root/'final.py'))['anim'](s,701,q)
 for f in [1000,980,1015,961,990]:
  s.frame_set(f)
  tr=[BVHTree.FromObject(o,dg)for o in O[2:]]
  for i,h in enumerate('LR'):
   H=P(O[i])[::8];W=np.array(B['Wrist.'+h].matrix);Q=(H-W[:3,3]*1000)@W[:3,:3]
   Y=np.min(np.array([[t.find_nearest(x)[3]*1000 for x in (H*.001).tolist()]for t in tr]),0)
   R=np.min(np.array([[a*1000-93 if (a:=t.ray_cast((x*.001,y*.001,(z+93)*.001),(0,0,-1),.21)[3])is not None else 999 for x,y,z in H.tolist()]for t in tr]),0)
   groups=[(Q[:,1]>85)&(Q[:,2]>-27),(Q[:,1]>113)&(Q[:,2]>-27),(Q[:,1]>75)&(Q[:,2]<-27),Q[:,1]>110]
   print(k,f,h,[(round(Y[g].min(),1),round(R[g].min(),1))for g in groups],flush=True)

