"""V53.9. PMX leg rebind. Shared fold and deformation on the stockings."""
from pathlib import Path
import numpy as np,bpy
from mathutils.kdtree import KDTree
R=Path(__file__).resolve().parents[2]
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3.-2.*t)
def apply(sc,oo,src,mode=0):
 data=dict(np.load(R/'V52.9/Temp/ref/X.npz'))
 assert src['sha256']==str(data['sha'])
 xyz=data['p'];wt=data['ws'];ids=data['ids'];nn=data['n'].tolist()
 ref=np.load(R/'V53.4/Temp/result.npz')['p']
 trees=[]
 for sign,slot,side in [(1,9,'左'),(-1,10,'右')]:
  sel=np.flatnonzero((data['part']==slot)&(xyz[:,0]*sign>0)&(xyz[:,2]>325)&(xyz[:,2]<771))
  T=KDTree(len(sel))
  for i in sel:T.insert(xyz[i],int(i))
  T.balance()
  names=[side+'足D',side+'ひざD']
  labels=[nn.index(b)for b in names]
  trees.append((T,names,(wt*(ids==labels[0])).sum(1)))
 for n in ['0972','0959','0960','0965','0966']:
  o=oo[n]
  if n=='0972':
   for m in list(o.modifiers):
    if m.name.startswith('V53.8'):
     if m.type=='VERTEX_WEIGHT_MIX':m.driver_remove('mask_constant')
     o.modifiers.remove(m)
   for g in list(o.vertex_groups):
    if g.name.startswith(('V53.8','538 · '))or g.name in ('左足D','左ひざD','右足D','右ひざD'):o.vertex_groups.remove(g)
  arm=next(m for m in o.modifiers if m.type=='ARMATURE')
  assert np.max(np.abs(np.array(src.matrix_world)-np.array(o.matrix_world)))<1.e-5
  groups=[[o.vertex_groups.new(name=b)for b in names]for tr,names,w in trees]
  ctl=o.vertex_groups.new(name='V53.9 · 小刻膝周完整权重')
  p=np.array([v.co[:] for v in o.data.vertices])*1000.
  tags=[o.vertex_groups.new(name='V53.9 · '+side+' · 屈膝应用区')for side in '左右']
  count=0
  for i,(x,y,z) in enumerate(p):
   a=smooth(344.,430.,z)*smooth(775.,675.,z)
   # The back of the donor knee folds through the calf. Keep its
   # original weighting on the patella and both sides and lengthen
   # the posterior compression transition. Match stocking and leg.
   a*=1-(1.-np.interp(z,[430,475,500,520,540,562,580,596,609,630,653,672,705],[.74,.74,.65,.47,.32,.19,.21,.42,.68,.81,.90,.95,1.]))*smooth(3.,30.,y)
   if n!='0972':
    a=min(1.,a+.34*smooth(449.,487.,z)*smooth(8.,47.,y)*smooth(78.,106.,abs(x)))
   else:a*=1.-.28*smooth(455.,492.,z)*smooth(535.,500.,z)*smooth(25.,48.,y)*smooth(89.,118.,abs(x))
   if a<.000001:continue
   sg=int(x<0)
   tr,names,wa=trees[sg]
   pos=ref[i] if n=='0972'else p[i]
   if n=='0972':
    _,k,d=tr.find(pos)
    w=wa[k]
   else:
    hits=tr.find_n(pos,5)
    w=np.average([wa[k]for _,k,d in hits],weights=[1/(1+d*d)for _,k,d in hits])
   for g,h in zip(groups[sg],(w,1.-w)):
    if h>0:g.add([i],float(h),'REPLACE')
   ctl.add([i],float(a),'REPLACE')
   tags[sg].add([i],float(a),'REPLACE')
   count+=1
  for g,(_,names,_) in zip(tags,trees):
   gate=o.modifiers.new('V53.9 · '+names[0][0]+' · 按屈膝角过渡','VERTEX_WEIGHT_MIX')
   gate.vertex_group_a=ctl.name;gate.mix_set='AND';gate.vertex_group_b=g.name
   gate.mix_mode='SUB';gate.default_weight_b=1.;gate.mask_constant=1.
   driver=gate.driver_add('mask_constant').driver;driver.type='SCRIPTED'
   var=driver.variables.new();var.name='bend';var.type='ROTATION_DIFF'
   for name,target in zip(names,var.targets):target.id=src;target.bone_target=name
   driver.expression='0.5+0.5*cos(3.14159265*min(1.0,max(0.0,(bend-0.085)/0.5)))'
   o.modifiers.move(len(o.modifiers)-1,o.modifiers.find(arm.name))
  mod=o.modifiers.new('V53.9 · 双膝与袜筒同源蒙皮','ARMATURE')
  mod.object=src;mod.use_deform_preserve_volume=False;mod.use_multi_modifier=True
  mod.use_vertex_groups=True;mod.use_bone_envelopes=False;mod.vertex_group=ctl.name
  o.modifiers.move(len(o.modifiers)-1,o.modifiers.find(arm.name)+1)
  print('knee',n,count)
 bpy.context.view_layer.update()
