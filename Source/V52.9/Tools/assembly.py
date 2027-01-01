from start529 import *
from pose529 import ease,config
import sleeve529,curve529,left529
def clone(base,k):
 scene=B.scenes.new(k);scene.world=base.world;scene['trial']=k
 scene.render.fps=24
 scene.frame_start=1;scene.frame_end=109
 lut={}
 for col in [base.collection,*base.collection.children]:
  if not col.objects:continue
  c=B.collections.new(k+' / '+col.name.split('/')[-1]);scene.collection.children.link(c)
  for o in col.objects:
   if o not in lut:
    ob=o.copy();lut[o]=ob
    if o.type in {'CAMERA','ARMATURE','MESH'}:ob.data=o.data.copy()
    if o.type=='CAMERA':scene.camera=ob
    if o.type=='MESH':
     tag=v8.getid(o);ob['id524']=tag;ob.name=k+' / '+tag
    if o.type=='ARMATURE':ob.name=k+' / Keystone';ob.animation_data_clear()
   c.objects.link(lut[o])
 assert len(lut)==len(base.objects)
 for o,ob in lut.items():
  if o.parent in lut:ob.parent=lut[o.parent]
  for m in ob.modifiers:
   if hasattr(m,'object')and m.object in lut:m.object=lut[m.object]
   if m.type=='NODES'and m.node_group and m.name.startswith('50'):
    m.node_group=m.node_group.copy()
    for nd in m.node_group.nodes:
     for pin in nd.inputs:
      if pin.type=='OBJECT'and pin.default_value in lut:pin.default_value=lut[pin.default_value]
  for c in ob.constraints:
   if hasattr(c,'target')and c.target in lut:c.target=lut[c.target]
  if ob.type=='ARMATURE':
   for b in ob.pose.bones:
    for c in b.constraints:
     if hasattr(c,'target')and c.target in lut:c.target=lut[c.target]
 C.window.scene=scene;scene.frame_set(0);C.view_layer.update()
 return scene
def ids(sc):return {v8.getid(o):o for o in sc.objects if o.type=='MESH'}
def rigof(sc):return next(o for o in sc.objects if o.type=='ARMATURE')
def coords(d):
 a=np.empty((len(d),3),'f');d.foreach_get('co',a.ravel());return a
def offset(o,label,dx):
 if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
 k=o.shape_key_add(name=label,from_mix=False)
 k.data.foreach_set('co',np.asarray(coords(k.data)+dx,'f').ravel());o.data.update();return k
def add_key(sc,src,name,skip=()):
 result=[]
 for n,ob in ids(src).items():
  if n in skip or not ob.data.shape_keys:continue
  k=ob.data.shape_keys.key_blocks.get(name)
  if k:result.append(offset(ids(sc)[n],name,coords(k.data)-coords(k.relative_key.data)))
 return result
def hair(o):
 p=coords(o.data.vertices).astype(float)*1000
 x,y,z=p.T;ss=curve529.ss
 w=ss((abs(x)-54)/36)*ss((1538-z)/77)*ss((y+37)/48)
 ds=np.column_stack([-5*x/118,np.full(len(x),68.),np.full(len(x),36.)])*w[:,None]
 ds[:,0]+=24*ss((-x-79)/27)*ss((1490-z)/34)*ss((y+46)/21)*ss((67-y)/54)
 return offset(o,'529 · 发梢向后让袖',ds*.001)
def create(sc,srcs,lev):
 d=ids(sc);old=not lev;ra=rigof(sc);fit={}
 sc['source']='V52.8 / AR2'
 fit['base']=forge.dress(d['Metal'],3,3)
 if lev:fit['curve']=curve529.apply(sc,lev)
 apply_pose(sc,0)
 if lev:fit['sleeve']=sleeve529.setup(sc)
 relax=add_key(sc,srcs['RR2'],'V523_RelaxFit',[] if old else ['0954','0958','0000']) if old or 'norelax'not in args else []
 extra=left529.left_keys(sc) if not old else []
 up=add_key(sc,srcs['UR2'],'V525_RaiseFit')if old else []
 if old:
  for n in ['Metal','Seat']:
   o=ids(srcs['UR2'])[n];p=o.copy();p.data=o.data.copy()
   if n=='Metal':forge.dress(p,3,3)
   dx=coords(p.data.vertices)-coords(d[n].data.vertices)
   if np.abs(dx).max()>1.e-6:up.append(offset(d[n],'528 · 举臂铰接',dx))
   B.objects.remove(p)
 else:hk=hair(d['0538'])
 ref=rigof(srcs['RR2'])
 rot=[b for b in ra.pose.bones if b.name.startswith(('DEF-Shoulder.','DEF-UpperArm_1.','DEF-Forearm_1.','DEF-Wrist.','DEF-Finger_','DEF-RibCage','DEF-Chest','DEF-Neck','DEF-Head')) and 'Thumb'not in b.name]
 last={}
 # Key bone rotations in one action. Do not evaluate intermediate curves while inserting.
 snap={}
 for f in range(110):
  apply_pose(sc,f,old);p=min(f-1,73-f);a,w=config(f,'R',old)[6:8]
  relaxB=ease(1-p/7) if 1<=f<=73 else (1. if f>73 else 0.)
  for b in rot:
   if f and not b.name.startswith('DEF-Finger_') and b.name.endswith(('.R','.L')) and 'Shoulder'not in b.name:
    delta=ref.pose.bones[b.name].matrix_basis.to_quaternion()
    wt=relaxB*(1-w if b.name.endswith('.R') else 1.)
    if wt and (old or 'exact' in args):
     b.rotation_quaternion=b.rotation_quaternion.slerp(delta,wt)
   if b.name in last and b.rotation_quaternion.dot(last[b.name])<0:b.rotation_quaternion.negate()
   last[b.name]=b.rotation_quaternion.copy()
  snap[f]=({b.name:tuple(b.rotation_quaternion)for b in rot},{b.name:tuple(b.location)for b in rot if 'Shoulder'in b.name},a,w,relaxB)
 for f,(quats,locs,a,w,relaxB) in snap.items():
  for b in rot:
   b.rotation_quaternion=quats[b.name];b.keyframe_insert('rotation_quaternion',frame=f,group=b.name)
   if b.name in locs:b.location=locs[b.name];b.keyframe_insert('location',frame=f,group=b.name)
  for key in relax:key.value=relaxB*(1-w);key.keyframe_insert('value',frame=f)
  for key in extra:key.value=relaxB*w;key.keyframe_insert('value',frame=f)
  for key in up:key.value=a;key.keyframe_insert('value',frame=f)
  if not old:
   hk.value=ease((min(f-1,73-f)-13)/17)
   hk.keyframe_insert('value',frame=f)
 ra['pose529']=True;ra.animation_data.action.name=sc['trial']+' · 过顶与招手'
 for f,t in [(0,'A 字'),(1,'自然垂臂'),(13,'平举'),(25,'斜上'),(37,'过顶'),(49,'回落'),(61,'平举'),(73,'垂臂'),(85,'单臂抬起'),(97,'招手'),(109,'结束')]:sc.timeline_markers.new(t,frame=f)
 sc.frame_set(1);C.view_layer.update()
 v8.inspect_links(sc)
 return fit

