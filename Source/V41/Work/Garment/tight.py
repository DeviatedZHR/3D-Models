"""V41 A/B read-only diagnostic. Frame-specific orthographic visibility, all distances mm."""
from pathlib import Path
import runpy,sys,json,bpy,numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
mod=runpy.run_path(str(p/'frames.py'))
out=mod['out'];cams={f:c for f,c in mod['cams'].items() if f in ['1058','1065']}
def unit(x):return x/max(np.linalg.norm(x),1.e-12)
def hits(a,b):
 # Moeller-Trumbore for the three edges of a vs triangles b.
 p=a;u=a[:,[1,2,0]]-p;v0=b[:,:1];e=b[:,1:2]-v0;f=b[:,2:]-v0
 h=np.cross(u,f);det=(e*h).sum(2);s=p-v0;q=np.cross(s,e);inv=1/np.where(abs(det)>1e-8,det,np.inf)
 x=inv*(s*h).sum(2);y=inv*(u*q).sum(2);t=inv*(f*q).sum(2)
 m=(abs(det)>1e-8)&(x>=-1e-6)&(y>=-1e-6)&(x+y<=1.000001)&(t>=-1.e-6)&(t<=1.000001)
 return np.where(m[:,:,None],p+u*t[:,:,None],np.nan)
def cut(a,b):
 y=np.concatenate((hits(a,b),hits(b,a)),axis=1);ww=np.isfinite(y[:,:,0]);ids=np.where(ww.sum(1)>=2)[0];yy=y[ids]
 start=yy[np.arange(len(ids)),ww[ids].argmax(1)]
 delta=np.nan_to_num(yy-start[:,None]);end=delta[np.arange(len(ids)),(delta*delta).sum(2).argmax(1)]
 return start,end
def geometry(o,dg):
 e=o.evaluated_get(dg);m=e.data
 a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel())
 r=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',r.ravel())
 W=np.array(e.matrix_world)
 return 1000*(a@W[:3,:3].T+W[:3,3]),r
cl=['阔口袖筒.L','阔口袖筒.R','连肩长袖.L','连肩长袖.R','白色内袖.L','白色内袖.R','钴蓝','挂颈内裙','侧裙','左叶','右叶','蓝缎','袖箍与星扣.L','袖箍与星扣.R','下摆铆钉']
defs=['31 · '+n for n in cl]+['手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 肩部翻领','31 · 及膝袜.L','31 · 及膝袜.R','31 · 银星胸','31 · 斜襟','31 · 侧腰','31 · 立领']
def px(a,b):return [(i,j)for i in a for j in b]
panel=[6,7,8,14];lower=[17,18,20,21]
groups={'left':px([15],panel),'right':px([16],panel),'cuff':px([0,1],panel),'long':px([2,3],panel),'leg':px([15,16],lower),'lower':px(lower,panel),'liner':[(4,2),(5,3)],'tie':px([9,10,11],[15,16,0,1,2,3]),'metal':px([12,13],panel+[9,10,11])+px([15,16,0,1,2,3],[22,23,24]),'decor':[(11,6),(11,7)],'bodySleeve':px(lower,[0,1,2,3,4,5])}
groups.update({'skirtSelf':[(7,7)],'coatSelf':[(6,6)],'sideSelf':[(8,8)],'looseSelf':[(0,0),(1,1),(2,2),(3,3)],'panels':[(7,8),(6,7),(6,8)]})
def run(k):
 s=mod['load'](k)
 objs={o.get('Source',o.name):o for o in s.objects if o.type=='MESH' and not o.hide_render}
 def pick(n):return next(o for name,o in objs.items()if name.startswith(n))
 main=[pick(n)for n in defs]
 extra=[o for o in objs.values() if o not in main and o.visible_get() and o.visible_camera]
 print('Loaded objects',len(main),len(extra),flush=True)
 dg=bpy.context.evaluated_depsgraph_get()
 rig=s.objects['RIG_FEMEND' if k=='A' else 'Keystone'];wrist=[]
 for j in range(2):
  pts,fac=geometry(main[15+j],dg)
  bone=rig.pose.bones['DEF-Wrist.'+'LR'[j]];q=np.array(rig.matrix_world@bone.matrix)
  axis=unit(q[:3,1]);w=q[:3,3]*1000
  pr=(pts-w)@axis
  print('F1 wrist',j,w.round(2),axis.round(3),pr.min(),pr.max(),flush=True)
  wrist.append(pr[fac].mean(1)>15)
 outdata={'objects':[o.name for o in main],'source':[o.get('Source',o.name) for o in main],'clips':{},'front':{}}
 for fi,cam in cams.items():
  if not cam['master'] and k=='A':continue
  s.frame_set(int(fi));bpy.context.view_layer.update()
  origin=np.array(cam['target'])*1000;axis=unit(np.array(cam['position'])*1000-origin);up=np.array(cam['up']);basis=np.stack([unit(np.cross(up,axis)),-up],axis=1)
  scale=cam['width']/(1000*cam['height_m']);center=cam['width']*.5
  X,F=zip(*(geometry(o,dg)for o in main+extra))
  bb=[(x.min(0),x.max(0))for x in X[:len(main)]];m=np.cumsum([0]+[len(x)for x in X])
  coarse=BVHTree.FromPolygons(np.vstack(X).tolist(),np.vstack([r+i for i,r in zip(m,F)]).tolist(),all_triangles=True)
  tr={}
  def tree(i):
   if i not in tr:tr[i]=BVHTree.FromPolygons(X[i].tolist(),F[i].tolist(),all_triangles=True)
   return tr[i]
  stats={};overlays={}
  for name,pairs in groups.items():
   n=0;lines=[];nHand=0;raw={}
   for i,j in pairs:
    if (bb[i][0]>bb[j][1]).any() or (bb[j][0]>bb[i][1]).any():continue
    h=tree(i).overlap(tree(j))
    if not h:continue
    u,w=np.array(h).T
    if i==j:
     u,w=u[u<w],w[u<w]
     # Exclude adjacent facets sharing any vertex or a coincident seam within 0.08 mm.
     delta=X[i][F[i][u]][:,:,None]-X[j][F[j][w]][:,None]
     keep=(np.einsum('nijk,nijk->nij',delta,delta)>.0064).all((1,2))
     u,w=u[keep],w[keep]
     if not len(u):continue
    n+=len(u);raw[f'{i}-{j}']=len(u)
    if i in (15,16):nHand+=int(np.sum(wrist[i-15][u]))
    lines.append(cut(X[i][F[i][u]],X[j][F[j][w]]))
   st={'pairs':n,'raw':raw,'wrist15':nHand,'mm':0,'front_mm':0,'frame_mm':0}
   stats[name]=st
   if not lines:continue
   a,d=[np.vstack(z)for z in zip(*lines)];st['mm']=round(np.linalg.norm(d,axis=1).sum(),3)
   projected=np.linalg.norm(d@basis,axis=1);N=np.maximum(1,np.ceil(projected/.72).astype(int))
   ids=np.repeat(np.arange(len(N)),N);step=d[ids]/N[ids,None];sub=np.arange(len(ids))-np.repeat(np.cumsum(N)-N,N)
   mid=a[ids]+step*(sub[:,None]+.5)
   pixel=(mid-origin)@basis*scale+center
   inside=(np.abs(pixel-center)<center).all(1)&(projected[ids]>.0001)
   L=projected[ids]/N[ids];st['frame_mm']=round(L[inside].sum(),3)
   yes=np.zeros(len(mid),bool)
   for ix in np.flatnonzero(inside):
    yes[ix]=coarse.ray_cast((mid[ix]+axis*.03).tolist(),axis.tolist(),4000.)[0]is None
   st['front_mm']=round(L[yes].sum(),3)
   if yes.any():
    pp=pixel[yes];vv=step[yes]@basis*scale*.5
    overlays[name]=np.hstack([pp-vv,pp+vv]).round(2).tolist()
  print(k,fi,[(n,r['pairs'],r['wrist15'],r['front_mm'])for n,r in stats.items() if r['pairs']],flush=True)
  outdata['clips'][fi]=stats;outdata['front'][fi]=overlays
  del tr,coarse
  (p/(k+'_tight.json')).write_text(json.dumps(outdata,ensure_ascii=False,default=float),'utf8')
for k in sys.argv[-1]:run(k)

