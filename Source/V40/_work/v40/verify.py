import bpy,sys,numpy as np,json,time,csv
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'fitR.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);rig=s.objects['Keystone']
objs={o.name:o for o in s.objects if o.name.startswith('Game_')or o.name=='Keystone'}
def attach(src):
 with bpy.data.libraries.load(str(p/(src+'Raw.blend')),link=False)as(a,b):b.objects=list(objs)
 items=b.objects
 for o in items:s.collection.objects.link(o)
 return dict(zip(objs,items))
def geo(o,d):
 e=o.evaluated_get(d);x=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',x.ravel());w=np.array(e.matrix_world,dtype='f');return x@w[:3,:3].T+w[:3,3]
def uv(o):
 u=o.data.uv_layers.active
 if not u:return np.zeros((1,2))
 a=np.empty((len(u.data),2),'f');u.data.foreach_get('uv',a.ravel());return a
def weights(o):
 n=[g.name for g in o.vertex_groups]
 return {(v.index,n[g.group]):float(g.weight) for v in o.data.vertices for g in v.groups if g.weight>0}
a=attach('Keystone');s.frame_set(1)
d=bpy.context.evaluated_depsgraph_get()
stats={};difs=[]
for k,o in objs.items():
 if o.type!='MESH':continue
 c=a[k];x=geo(o,d);y=geo(c,d)
 U,V=uv(o),uv(c)
 if U.shape!=V.shape:
  def lookup(ob,v):return {(l.vertex_index,*np.round(x,6))for x,l in zip(v,ob.data.loops)}
  du=len(lookup(o,U)^lookup(c,V))
  t={tuple(i.vertices)for i in o.data.polygons}-{tuple(i.vertices)for i in c.data.polygons}
  for f in t:difs.append([k,f,next(i.area for i in o.data.polygons if tuple(i.vertices)==f)])
 else:du=float(abs(U-V).max())
 w=weights(o);g=weights(c)
 keys=lambda i:[b.name for b in i.data.shape_keys.key_blocks][1:]if i.data.shape_keys else []
 stats[k]=[len(x),len(o.data.loop_triangles),len(c.data.loop_triangles),round(float(np.linalg.norm(x-y,axis=1).max())*1000,5),du,max([abs(w.get(i,0)-g.get(i,0))for i in w.keys()|g.keys()]+[0]),len(keys(o)),len(keys(c)),list(set(keys(o))^set(keys(c))),max(len(v.groups)for v in c.data.vertices)]
print('STATS',np.max([[*i[:8],i[-1]] for i in stats.values()],0),difs[:4],flush=True)
for o in a.values():bpy.data.objects.remove(o,do_unlink=True)
a=attach('Full');s.frame_set(701);d=bpy.context.evaluated_depsgraph_get()
frames={};maxes={};all_r=[]
for f in range(701,1277):
 s.frame_set(f);worst=[];acc=0;cnt=0
 for k,o in objs.items():
  if o.type!='MESH':continue
  diff=(geo(o,d)-geo(a[k],d))*1000;sq=np.sum(diff*diff,axis=1)
  acc+=float(np.sum(sq));cnt+=len(sq);z=float(np.sqrt(sq.max()))
  if k not in maxes or z>maxes[k][0]:maxes[k]=[z,f]
  worst.append((z,k))
 root=lambda r:np.array((r.matrix_world@r.pose.bones['Root'].matrix).translation)
 v=root(rig);all_r.append(v)
 frames[f]=[round(float(np.sqrt(acc/cnt)),6),*max(worst),float(np.linalg.norm(root(a['Keystone'])-v)*1000)]
 if f%100==0:print('progress',f,frames[f],flush=True)
print('worst',sorted([(t,k)for k,t in maxes.items()],reverse=True)[:8],flush=True)
(p/'round.json').write_text(json.dumps(dict(mesh=stats,diff=difs,frames=frames,maxes=maxes,rootRange=np.ptp(all_r,axis=0).tolist()),indent=1))

