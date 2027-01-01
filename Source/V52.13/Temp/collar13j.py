"""V52.13 - harmonise shoulder binding through a doubled satin roll."""
import bpy,numpy as np
def points(m):
 p=np.empty((len(m),3),'f');m.foreach_get('co',p.ravel());return p.astype('d')*1000
def ease(x):
 t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def posed(o):return points(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices)
def binding(o,names):
 return np.asarray([[sum(g.weight for g in v.groups if o.vertex_groups[g.group].name==n)for n in names]for v in o.data.vertices])
def write(o,names,w,ids=None):
 if ids is None:ids=np.arange(len(w))
 for n,r in zip(names,w.T):
  g=o.vertex_groups.get(n)or o.vertex_groups.new(name=n)
  g.remove(ids.tolist())
  for i in np.flatnonzero(r>.000001):g.add([int(ids[i])],float(r[i]),'REPLACE')
 o.data.update()
def apply(sc,ob,sigma=21.,narrow=3.2):
 o=ob['0937'];s=ob['0943'];p=posed(o);q=posed(s)
 x,y,z=p.T;X=abs(x)
 i,j=np.where(np.linalg.norm(p[:,None,:]-q[None,:,:],axis=-1)<.01)
 assert len(i)==49,len(i)
 # The folded lip and its lining need one smooth rotation field. Preserve sleeve
 # articulation on the side panel, and pin the central overlap to the clasp frame.
 names=['DEF-Chest']+[a+'.'+b for a in ['DEF-Shoulder','DEF-UpperArm_1','V36-Rigid-UpperArm_1'] for b in 'LR']+['V36-Rigid-Chest']
 w=binding(o,names);ws=binding(s,names);w[i]=ws[j]
 diff=lambda a,b:np.sum((a[:,None]-b[None,:])**2,axis=2)
 kernel=np.exp(-diff(p,p)/(2*sigma**2));kernel/=kernel.sum(1)[:,None]
 t=kernel@w
 amount=1.-.95*ease((X-135)/28)*ease((y+62)/28)*ease((49-y)/22)
 t=t*amount[:,None]+w*(1-amount[:,None])
 hold=ease((68-X)/27)*ease((-y-97)/18)
 t*=1-hold[:,None];t[:,-1]+=hold
 t/=np.maximum(t.sum(1),1e-9)[:,None]
 write(o,names,t);write(s,names,t[i],j)
 d=np.zeros_like(p);d[:,0]=-np.sign(x)*ease((X-169)/15)*ease((z-1294)/45)*narrow

 # Offsets in millimetres at the seam cap and rear crease of the T1 pattern.
 # The sleeve gusset (0974) inherits the new edge through its existing modifier.
 d[[323,324]]=(1.2,-.6,3.35)
 d[321]=(0.,0.,2.)
 d[327]=(1.9,-.65,0.)
 d[0]=(0.,0.,1.35)
 d[36]=(-1.8,0.,0.)
 d[33]=(-.5,0.,0.)
 d[461]=(-1.3,-1.9,-1.3)
 d[499]=(1.8,3.2,0.)
 d[1027]=(1.,-1.,-2.5)
 d[1026]=(0.,0.,-1.)
 d[465]=(0.,0.,2.)
 d[650]=(1.,.7,1.)
 d[995]=(-.15,0.,1.22)

 keys={k.name:k for k in o.data.shape_keys.key_blocks}
 sk={k.name:k for k in s.data.shape_keys.key_blocks}
 start=points(keys['Basis'].data);seam=points(sk['Basis'].data)
 for k,u in list(keys.items())[1:]:
  if k not in sk:continue
  v=sk[k];du=points(u.data)-start
  dv=points(v.data)-seam;du[i]=dv[j]
  du=(kernel@du*amount[:,None]+du*(1-amount[:,None]))*(1-hold[:,None])
  # Corrections are driven by shoulder motion, independent of the test timeline.
  if '双肩前伸' in k or '外展上举' in k:
   left=k.endswith('L')
   m=ease((x if left else -x)/44)
   if '双肩前伸' in k:
    if not left:du[:,0]+=6*ease((-y-51)/15)*ease((X-58)/19)*ease((120-X)/27)*m
    du[:,1]-=7*ease((-y-35)/39)*ease((X-78)/16)*ease((134-X)/17)*m*(1. if left else 0.)
    du[:,2]+=(8.5 if left else 7.)*ease((-y-38)/27)*ease((X-70)/30)*ease((156-X)/22 if left else (134-X)/24)*m
   else:
    du[:,1]-=3.8*ease((-y-60)/22)*ease((X-79)/16)*ease((145-X)/29)*m
    du[:,2]+=3.2*ease((-y-34)/27)*ease((X-67)/23)*ease((158-X)/23)*m
    if not left:
     du[[614,611,613],2]+=1.4
     du[117,1:]-=.6
     du[:,2]+=2.1*ease((-y-78)/18)*ease((X-40)/16)*ease((98-X)/26)*m
  dv[j]=du[i]
  u.data.foreach_set('co',np.asarray((start+du)*.001,'f').ravel())
  v.data.foreach_set('co',np.asarray((seam+dv)*.001,'f').ravel())
 for obj,offset in ((o,d),(s,np.zeros_like(q))):
  if obj==s:offset[j]=d[i]
  for k in obj.data.shape_keys.key_blocks:k.data.foreach_set('co',np.asarray((points(k.data)+offset)*.001,'f').ravel())
  obj.data.vertices.foreach_set('co',np.asarray((points(obj.data.vertices)+offset)*.001,'f').ravel())
  obj.data.shape_keys.update_tag();obj.data.update()
 bpy.context.view_layer.update()
 # Keep the previous skin-clearance pass available, disabled. Applying it a
 # second time would separate the two stitched edges and fold the lining over.
 assert o.modifiers[-1].type=='NODES'
 o.modifiers[-1].show_render=False;o.modifiers[-1].show_viewport=False
 bpy.context.view_layer.update()
 return dict(width=sigma,blend=float(amount.mean()),linked=len(i),narrow=narrow)
