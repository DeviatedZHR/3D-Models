import bpy,runpy,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.kdtree import KDTree
def pivots(s):
 R=s.objects['RIG_FEMEND'];B=R.pose.bones
 spec={}
 for i,side in [(1,'L'),(-1,'R')]:
  for z,ty in [(895,'D'),(920,'U')]:
   spec['V36-Wing-'+ty+'.'+side]=('DEF-Spine',(i*105,83,1061),(i*(183 if ty=='D' else 260),152,z))
 for k,q in zip(('Scarf.L','Scarf.R','Ribbon'),[(6,-137,1154),(-53,-138,1154),(78,-81,1113)]):
  spec['V36-'+k]=('DEF-Chest',(0,-123,1250),q)
 vl=bpy.context.view_layer;vl.update()
 # convert world A-pose pivots into native skeleton rest coordinates
 rests={k:b.bone.matrix_local@b.matrix.inverted()@R.matrix_world.inverted()for k,b in ((k,B[k])for k in ('DEF-Spine','DEF-Chest'))}
 old=vl.objects.active;sel=list(bpy.context.selected_objects)
 h=R.hide_get();hv=R.hide_viewport;l=R.hide_select;R.hide_viewport=False;R.hide_set(False);R.hide_select=False
 for o in sel:o.select_set(False)
 R.select_set(True);vl.objects.active=R
 c=R.data.collections.new('36 · 光羽与领巾 · 预留')
 bpy.ops.object.mode_set(mode='EDIT')
 try:
  for name,(k,a,b)in spec.items():
   e=R.data.edit_bones.new(name);e.head=rests[k]@(Vector(a)/1000);e.tail=rests[k]@(Vector(b)/1000);e.parent=R.data.edit_bones[k];e.use_connect=False;e.use_deform=True;c.assign(e)
 finally:
  bpy.ops.object.mode_set(mode='OBJECT');R.select_set(False)
  for o in sel:o.select_set(True)
  vl.objects.active=old;R.hide_set(h);R.hide_viewport=hv;R.hide_select=l
 c.is_visible=False
 vl.update()
 # associate solid feather and its individual glints/accents using closest surface
 plumes=[o for o in s.objects if o.name.startswith('光羽 · ') and o.parent==R]
 tree=KDTree(sum(len(o.data.vertices)for o in plumes));keys=[]
 for i,o in enumerate(plumes):
  side='L'if (o.matrix_world@o.data.vertices[0].co).x>0 else 'R'
  keys.append('V36-Wing-'+('U'if '上部' in o.name else 'D')+'.'+side)
  for p in o.data.vertices:tree.insert(o.matrix_world@p.co,i)
 tree.balance()
 def mat(k):
  pb=R.pose.bones[k];return R.matrix_world@pb.matrix@Matrix.Translation((0,pb.bone.length,0))
 mapping={}
 for o in s.objects:
  if o.parent!=R or o.parent_bone!='DEF-Spine' or not o.name.startswith(('光羽 ·','尾翼 ·','流光 ·','碎光 ·','碎片 ·')):continue
  if o in plumes:i=plumes.index(o)
  else:
   if o.type=='CURVE':pp=[o.matrix_world@p.co.xyz for sp in o.data.splines for p in list(sp.bezier_points)+list(sp.points)]
   else:pp=[o.matrix_world@p.co for p in o.data.vertices]
   i=int(np.bincount([tree.find(q)[1] for q in pp]).argmax())
  name=keys[i];a=mat(name).inverted()@mat(o.parent_bone)@o.matrix_parent_inverse
  o.parent_bone=name;o.matrix_parent_inverse=a;mapping[o.name]=name
 vl.update()
 assert len(mapping)==230,len(mapping)
 o=s.objects['银发 · 11 主体 / 颞侧 / 后颈']
 # five explicit secondary-motion masks, independent of V35 styling vertex groups
 buckets=['Fringe','Cheek.L','Cheek.R','Rear.L','Rear.R']
 gs=[o.vertex_groups.new(name='36.Spring.'+k)for k in buckets]
 for u in o.data.vertices:
  x,y,z=o.matrix_world@u.co*1000.
  t=min(1.,max(0.,(1640-z)/188));t=t*t*(3-2*t)
  idx=0 if y< -48 and abs(x)<69 else (1 if x>=0 else 2)if y<28 else (3 if x>=0 else 4)
  gs[idx].add([u.index],t,'REPLACE')
 return dict(feathers=mapping,controls=spec,masks=[g.name for g in gs])
