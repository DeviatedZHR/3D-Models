import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'));sys.dont_write_bytecode=True
from assembly import *
load(ROOT/'Temp/test2.blend');sc=next(s for s in B.scenes if s['trial']=='E2');C.window.scene=sc
names=['0937','0938','0939','0954','0958','0000','0010','0972'];o=ids(sc)['0538'];k=o.data.shape_keys.key_blocks[-1]
p=coords(o.data.vertices)*1000; x,y,z=p.T;ss=curve529.ss
sc.frame_set(37);C.view_layer.update()
print('key',k.name,k.value)
for f in [37,33,29]:
 sc.frame_set(f);C.view_layer.update()
 d=read_meshes(sc,names+['0538']);tr={n:bvh(d[n])for n in names};q,tri=d['0538'];hp=bvh((q,tri))
 for n in names:
  h=hp.overlap(tr[n])
  if not h:continue
  loc=q[tri[np.array(h)[:,0]]].reshape(-1,3);a=p[tri[np.array(h)[:,0]]].reshape(-1,3)
  print('RAW',f,n,len(h),np.round(a.min(0)),np.round(a.max(0)),np.round(loc.min(0)),np.round(loc.max(0)))
 if f!=37:continue
 success=[]
 for x0 in [38,45,54]:
  for y0 in [-60,-42,-30]:
   w=ss((abs(x)-x0)/(92-x0))*ss((1540-z)/77)*ss((y-y0)/(9-y0))*ss((153-y)/58)
   for back,up in [(54,30),(64,40),(72,38),(68,50),(82,46)]:
    for side in [0,-6]:
     ds=np.column_stack([side*x/118,np.full(len(x),back),np.full(len(x),up)])*w[:,None]
     k.data.foreach_set('co',np.asarray((p+ds)*.001,'f').ravel());o.data.shape_keys.update_tag();o.data.update();C.view_layer.update()
     m=read_meshes(sc,['0538']);tree=bvh(m['0538']);h=[len(tree.overlap(tr[n]))for n in names]
     success.append([sum(h),[x0,y0,back,up,side],h])
 print('BEST',sorted(success)[:6],flush=True)

