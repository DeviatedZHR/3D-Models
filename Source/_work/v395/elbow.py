"""Redistribute elbow bend around the shoulder-to-wrist axis, only where the sleeve contacts a panel.
Follows the measured pole frame. No displacement of either IK wrist."""
from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
def norm(x):return np.linalg.norm(x)
def unit(x):return x/max(1e-8,norm(x))
def sm(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def make(first,last):
 O=[sel('31 · '+n)for n in ('连肩长袖.L','连肩长袖.R','钴蓝','挂颈内裙','侧裙')]
 F=[tris(o) for o in O];G=[f.tolist()for f in F]
 ans=[]
 for t in range(first,last+1):
  s.frame_set(t);X=[P(o)for o in O];tr=[BVHTree.FromPolygons(x.tolist(),g,all_triangles=True)for x,g in zip(X,G)]
  row=[]
  for h,H in enumerate('LR'):
   def head(n):return np.array(B[n+'.'+H].head)*1000
   side=unit(head('Thigh')-np.array(B['Thigh.'+'RL'[h]].head)*1000)
   Q=B['POLE-UpperArm.'+H];w=head('Wrist');e=head('Forearm');a=head('UpperArm')
   axis=unit(w-a);y=e-a;ring=y-axis*(axis@y);T=unit(np.cross(axis,ring))
   # Evaluate the cloth patch that is actually intersected, not the whole upper arm.
   pairs=[i for k in (2,3,4)for i,j in tr[h].overlap(tr[k])]
   delta=np.zeros(3);ang=0.;rho=0.
   if pairs and w[2]<a[2]+40 and norm(ring)>8:
    I=np.unique(F[h][pairs]);patch=X[h][I]
    proximal=1.-np.linalg.norm(patch-e,axis=1)/189
    proj=side@T
    rv=np.max(proximal)
    rho=sm(rv/.58)*sm(len(I)/43)*sm((abs(proj)-.31)/.51)
    # Bound angular correction and lateral motion; leave the captured IK goal fixed.
    ang=np.sign(proj)*min(.34,40./norm(ring))*rho
    target=Vector(np.array(Q.head)-a*.001)
    delta=np.array(Quaternion(Vector(axis),float(ang))@target-target)
    par=np.array(Q.matrix)@np.linalg.inv(np.array(Q.matrix_basis))
    delta=np.linalg.solve(par[:3,:3],delta)
   row.append([*delta,math.degrees(ang),rho,len(pairs)])
  ans.append(row)
  if t%100==0:print(t,flush=True)
 D=np.array(ans);smo=np.array([1,4,9,13,9,4,1])/41
 for h in range(2):
  for i in range(3):
   D[:,h,i]=np.convolve(D[:,h,i],smo,'same')
 return D
def apply(s0,first=701,last=1276,solve=False):
 global s,R,B
 s=s0;R=s.objects['RIG_FEMEND'];B=R.pose.bones;at(first)
 if solve:
  D=make(first,last);np.save(v/'pole.npy',D)
 else:D=np.load(v/'pole.npy')
 A=R.animation_data.action
 for h,H in enumerate('LR'):
  path=B['POLE-UpperArm.'+H].path_from_id('location')
  C=[c for l in A.layers for st in l.strips for bg in st.channelbags for c in bg.fcurves if c.data_path==path]
  assert len(C)==3
  for c in C:
   pts=c.keyframe_points;x=np.empty((len(pts),2),'f');pts.foreach_get('co',x.ravel());t=x[:,0].astype(int)
   live=(t>=first)&(t<=last)
   x[live,1]+=D[t[live]-first,h,c.array_index];pts.foreach_set('co',x.ravel());c.update()
 slot=R.animation_data.action_slot;R.animation_data.action=None;R.animation_data.action=A;R.animation_data.action_slot=slot;R.update_tag()
 at(701)
if __name__=='__main__':
 s=load(v/(args[0]+'.blend'));apply(s,solve=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(v/'armset.blend'),compress=True,relative_remap=False)
