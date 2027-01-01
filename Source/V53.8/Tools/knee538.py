"""Regional direct PMX-D bind for the knee. No frame-dependent patches."""
from pathlib import Path
import bpy, numpy as np
from mathutils.kdtree import KDTree
R=Path(__file__).resolve().parents[1]
def smooth(a,b,val):
 q=np.clip((val-a)/(b-a),0.,1.)
 return q*q*(3.-2.*q)
def apply(sc,oo,src):
 skin=oo['0972']
 assert src.get('pmx_count')==777
 orig=next(m for m in skin.modifiers if m.type=='ARMATURE')
 assert orig.object!=src and len(orig.object.data.bones)==156
 assert all((skin.matrix_world-src.matrix_world)[i][j]**2<1.e-8 for i in range(4) for j in range(4))
 with np.load(R.parent/'V52.9/Temp/ref/X.npz')as data:
  assert src['sha256']==str(data['sha'])
  p=data['p'];ids=data['ids'];weights=data['ws'];names=data['n'];part=data['part']
  J=data['loc']
 control=skin.vertex_groups.new(name='V53.8 · 小刻膝盖直驱')
 points=np.array([v.co[:] for v in skin.data.vertices])*1000.
 stats={}
 for jp,sign,slot in [('左',1,9),('右',-1,10)]:
  # Each side inherits the two corresponding deform groups of the donor.
  # Its direct deformation is blended with the original cage through a
  # per-vertex mask. The inner side of the knee remains free to fold.
  names2=[jp+'足D',jp+'ひざD']
  for name in names2:
   assert not skin.vertex_groups.get(name)
   src.data.bones[name].use_deform=True
  groups=[skin.vertex_groups.new(name=n)for n in names2]
  labels=[int(np.nonzero(names==n)[0][0]) for n in names2]
  origin=J[labels[1]]
  inds=np.flatnonzero((part==slot)&(np.abs(p[:,2]-origin[2])<148.))
  tree=KDTree(len(inds))
  for i in inds:tree.insert(p[i],int(i))
  tree.balance()
  match=[]
  selector=skin.vertex_groups.new(name='538 · '+jp+' · 屈膝响应')
  for i,(x,y,z) in enumerate(points):
   dz=z-origin[2]
   if x*sign<0 or not -57.<dz<96.:continue
   r,j,dist=tree.find((x,y,z))
   assert dist<15,(i,j,dist)
   w=[float(weights[j][ids[j]==label].sum())for label in labels]
   assert abs(sum(w)-1)<1.e-4
   for g,q in zip(groups,w):
    if q>0:g.add([i],q,'REPLACE')
   gain=smooth(-56.,-20.,dz)*smooth(95.,34.,dz)*smooth(40.,-25.,y)*.415
   if gain>.0001:control.add([i],float(gain),'REPLACE');selector.add([i],float(gain),'REPLACE');match.append(dist)
  # M = gain - gate*gain. In extension the result is exactly the old mesh.
  # The gate changes continuously with relative D-bone orientation.
  gate=skin.modifiers.new('V53.8 · '+jp+' · 屈膝权重','VERTEX_WEIGHT_MIX')
  gate.vertex_group_a=control.name;gate.mix_set='AND';gate.vertex_group_b=selector.name
  gate.mix_mode='SUB';gate.default_weight_b=1.;gate.mask_constant=1.
  drv=gate.driver_add('mask_constant').driver;drv.type='SCRIPTED'
  var=drv.variables.new();var.name='bend';var.type='ROTATION_DIFF'
  for label,target in zip(names2,var.targets):target.id=src;target.bone_target=label
  drv.expression="0.5+0.5*cos(3.14159265*min(1.0,max(0.0,(bend-0.12)/0.68)))"
  skin.modifiers.move(len(skin.modifiers)-1,skin.modifiers.find(orig.name))
  stats[jp]=(len(match),float(np.median(match)),float(max(match)))
 mod=skin.modifiers.new('V53.8 · 小刻足D / ひざD','ARMATURE');mod.object=src
 mod.use_deform_preserve_volume=True;mod.use_multi_modifier=True
 mod.use_vertex_groups=True;mod.use_bone_envelopes=False;mod.vertex_group=control.name
 skin.modifiers.move(len(skin.modifiers)-1,skin.modifiers.find(orig.name)+1)
 skin['knee_source_538']=src['sha256']
 bpy.context.view_layer.update()
 return stats

