import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from start529 import *
from mathutils.geometry import barycentric_transform as bary
stamp=args[0];final=stamp=='final'
load(ROOT/('Blender/V52.9-基石少女.blend' if final else 'Temp/'+stamp+'.blend'))
ss={s['trial']:s for s in B.scenes}
primary=['0972','0010','0538','Dress','0940','0943','0937','0938','0939','0954','0958','0000','Metal','Pin','Seat','0948','0949','0950','0941','0942','0974']
pairs=[('0958','0937'),('0958','0940'),('0000','0938'),('0954','0939')]
checks=pairs+[(a,b)for a in ['0538','0010','0972']for b in ['0958','0954','0000','0938','0939','0937','0943','0940','0941','0942']]+[('0538','0010'),('0538','0972'),('0972','Dress'),('Dress','0937'),('Dress','0940'),('0937','0940'),('0937','0938'),('0937','0939'),('0940','0938'),('0940','0939')]
def frame(sc,f):
 sc.frame_set(f);C.view_layer.update()
 m=read_meshes(sc,primary)
 trees={k:bvh(t) for k,t in m.items()}
 hits={}
 for a,b in checks:
  pairs0=trees[a].overlap(trees[b])
  if len(pairs0):
   p,t=m[a];q,l=m[b];u,v=np.array(pairs0).T
   x=p[t[u]];y=q[l[v]]
   h=np.linalg.norm(x[:,:,None,:]-y[:,None,:,:],axis=-1).min((1,2))>.002
   if any(h):hits[a+'-'+b]=int(h.sum())
 links={}
 for a,b in pairs:
  part=a+'-'+b
  v=m[a][0];points=m[b][0];tri=m[b][1]
  ds=[trees[b].find_nearest(q) for q in v]
  if f==1:
   track[part]=[(ix,tri[ds[ix][2]],ds[ix][0]) for ix in np.argsort([x[3]for x in ds])[:30]]
   rest[b]=points;rest[a]=v
  dist=[np.linalg.norm(bary(point,*[Vector(r)for r in rest[b][tr]],*[Vector(r)for r in points[tr]])-Vector(v[ix]))for ix,tr,point in track[part]]
  links[part]=[round(min(x[3]for x in ds),3),round(float(np.median(dist)),3)]
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 skeleton=[[np.round(np.array(arm.pose.bones['DEF-'+n+'.'+side].head)*1000,3).tolist()for n in ['Shoulder','UpperArm_1','Forearm_1','Wrist']] for side in 'RL']
 md={n:(p*.001,i)for n,(p,i)in m.items()}
 c=v8.contacts(md,{'Metal','Seat','Pin'})
 return dict(links=links,hits=hits,metal=c['hits'],panels={i:len(v)for i,v in v8.panels(md).items()},skeleton=skeleton)
for k,sc in ss.items():
 if len(args)>1 and k not in args:continue
 C.window.scene=sc;out={};track={};rest={}
 for f in [*range(1,110),0]:
  out[f]=h=frame(sc,f)
  if f%12==1:print('FRAME',k,f,h['links'],h['hits'],h['metal'],flush=True)
 dump(ROOT/('Audit/'+k+'.json' if final else 'Temp/'+stamp+'-'+k+'.json'),out)

