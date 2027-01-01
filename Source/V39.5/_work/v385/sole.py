"""Mesh-space foot plant residual pass. Resolve actual already skinned shoes, with fixed pelvis and unchanged animation timing."""
import bpy,numpy as np,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent
def open_scene(name):
 bpy.ops.wm.open_mainfile(filepath=str(p/(name+'.blend')),load_ui=False,use_scripts=False)
 global s,rig,O
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 rig=s.objects['RIG_FEMEND'];O=[next(o for o in s.objects if o.name.startswith('31 · 皮鞋.'+h+' · 鞋底')) for h in 'LR']
def xyz(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
def track():
 feet=[[],[]]
 for f in range(701,1277):
  s.frame_set(f)
  for h,o in enumerate(O):feet[h].append(xyz(o))
  if f%80==0:print('read',f,flush=True)
 return [np.array(x)for x in feet]
def residual(X,h):
 D=np.zeros((len(X),3));low=X[:,:,2].min(1);z=np.clip(.095-low,0,5.4)
 z[:6]*=np.linspace(0,1,6)
 sl=slice(1092-701,1247-701)
 arc=np.load(p/'heel.npy')[h]
 z[sl]=np.maximum(z[sl],arc-low[sl])
 D[:,1]=-z
 # Estimate planted phase by intersecting the physical contact pads of adjacent frames.
 masks=(X[:,:,2]+z[:,None]<=3.05)
 w=np.zeros((len(X),2));valid=np.zeros(len(X),bool)
 for i in range(1092-700,1246-700):
  common=masks[i]&masks[i-1];points=X[i-1,common,:2]
  if len(points)<3:continue
  if np.linalg.norm(np.ptp(points,axis=0))<86:continue
  dx=np.median(X[i,common,:2]-points,0)
  if np.linalg.norm(dx)>15:continue
  w[i]=dx;valid[i]=True
 segments=np.split(np.flatnonzero(valid),np.where(np.diff(np.flatnonzero(valid))>1)[0]+1)
 Xoff=np.zeros((len(X),2))
 for seg in segments:
  if len(seg)<2:continue
  a,b=seg[0]-1,seg[-1]
  delta=-np.cumsum(w[a:b+1],axis=0)
  delta-=np.median(delta,axis=0)
  delta*=min(.94,12./max(np.linalg.norm(delta,axis=1).max(),1e-4))
  Xoff[a:b+1]=delta
  for n in range(1,5):
   Xoff[a-n]+=delta[0]*(1-n/5)**2
   Xoff[b+n]+=delta[-1]*(1-n/5)**2
 Xoff=np.vstack([Xoff[0],Xoff,Xoff[-1]])
 D[:,[0,2]]=.10*Xoff[:-2]+.80*Xoff[1:-1]+.10*Xoff[2:]
 print(h,'change',D.min(0),D.max(0),'orig',low.min(),flush=True)
 return D*.001
def guard():
 from mathutils.bvhtree import BVHTree
 sel=lambda k:next(o for o in s.objects if o.name.startswith('31 · '+k))
 o=sel('阔口袖筒.L');coat=sel('钴蓝开襟')
 def tree(o):
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  return BVHTree.FromPolygons(xyz(o).tolist(),[x.vertices[:]for x in e.data.loop_triangles],all_triangles=True)
 items=[sel(x)for x in ('挂颈内裙','侧裙','钴蓝','下摆')]+[o]
 acts=[a.data.shape_keys.animation_data.action for a in items]
 pairs=[c for ac in acts for l in ac.layers for st in l.strips for g in st.channelbags for c in g.fcurves if '39 · 裙摆' in c.data_path or '39 · ' in c.data_path and '弯'in c.data_path]
 assert len(pairs)>40
 source=[]
 for c in pairs:
  x=np.empty((len(c.keyframe_points),2),'f');c.keyframe_points.foreach_get('co',x.ravel());source.append(x)
 def step(x):
  s.frame_set(941)
  for c,pt in zip(pairs,source):
   data=pt.copy()
   data[:,1]*=1-x*(.5+.5*np.cos(np.clip((pt[:,0]-944)*np.pi/4,-np.pi,np.pi)))
   c.keyframe_points.foreach_set('co',data.ravel());c.update()
  for item in items:
   sk=item.data.shape_keys
   ac=sk.animation_data.action;sl=sk.animation_data.action_slot
   sk.animation_data.action=None;sk.animation_data.action=ac;sk.animation_data.action_slot=sl
   sk.update_tag();item.data.update()
  bpy.context.view_layer.update();s.frame_set(944)
  print(x, pairs[-1].evaluate(944),o.data.shape_keys.key_blocks['39 · 前后弯'].value, np.max(np.abs([k.value for k in coat.data.shape_keys.key_blocks if '裙摆' in k.name])),flush=True)
  return len(tree(o).overlap(tree(coat)))
 hits=step(0);project=0.
 print('CONTACT',hits,flush=True)
 if hits:
  for alpha in np.arange(.125,1.01,.125):
   nh=step(alpha);print('projection',alpha,nh,flush=True)
   if not nh:project=min(1.,alpha+.11);step(project);break
  if project==0:step(0.)
 after=[(s.frame_set(f),len(tree(o).overlap(tree(coat))))[1]for f in range(941,948)]
 print('checked',after,flush=True)
 (p/'cuff.json').write_text(json.dumps(dict(original=hits,attenuation=project,after=after)))
def apply(name,output,D):
 open_scene(name)
 if name=="live":guard()
 curves=rig.animation_data.action
 for ac,is_main in ((curves,True),(next(a for a in bpy.data.actions if a.name.startswith('38.5 C') and a.name.endswith('/ startstop')),False)):
  F=[c for l in ac.layers for st in l.strips for g in st.channelbags for c in g.fcurves]
  for i,h in enumerate('LR'):
   K=[c for c in F if c.data_path=='pose.bones["IK-Foot.'+h+'"].location']
   assert len(K)==3
   for c in K:
    for key in c.keyframe_points:
     j=round(key.co[0])-701+(0 if is_main else 391)
     key.co[1]+=float(D[i,j,c.array_index])
    c.update()
  ac['shoe_correction']='post-IK sole residual · mm / packed recipe'
 rig.update_tag();s.frame_set(702);s.frame_set(701)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p/(output+'.blend')),compress=True,relative_remap=False)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 if 'cached' not in args:
  open_scene('base');D=np.stack([residual(x,h) for h,x in enumerate(track())])
  np.save(p/'plant.npy',D)
 else:D=np.load(p/'plant.npy')
 if 'retry' not in args:apply('base','studio2',D)
 apply('live','motion5',D)
