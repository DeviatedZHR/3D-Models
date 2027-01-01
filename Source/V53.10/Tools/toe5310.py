"""Forward smooth forefoot rotation to the enclosed foot and both shoe panels.
No changes to joint centers, action, sole dimensions, normals, UV or shoe cut."""
import numpy as np
def apply(sc,oo,src):
 arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')
 for jp,side,parts in [('左','L',['0961','0962']),('右','R',['0963','0964'])]:
  name='DEF-Toes.'+side
  pivot=arm.data.bones[name].head_local.y*1000.
  for key in ['0972']+parts:
   o=oo[key];base=o.vertex_groups.get('V36-Rigid-Foot.'+side)
   assert base is not None
   if o.get('toe5310_'+side):continue
   to=o.vertex_groups.get(name) or o.vertex_groups.new(name=name)
   p=np.array([v.co[:] for v in o.data.vertices])*1000.
   # EX contact bands for the reference shoe have a smooth 50-60 mm transition;
   # centre the profile on the existing DEF-Toes axis rather than moving the bind.
   t=np.clip((pivot-p[:,1]+31.)/62.,0.,1.);t=t*t*(3.-2.*t)
   def get(v):return next((g.weight for g in v.groups if g.group==base.index),0.)
   pairs=[(i,get(o.data.vertices[i]))for i in np.flatnonzero(t>1e-6)]
   count=0
   for i,w in pairs:
    if w<1e-7:continue
    if t[i]>=1.:base.remove([int(i)])
    else:base.add([int(i)],float(w*(1.-t[i])),'REPLACE')
    to.add([int(i)],float(w*t[i]),'REPLACE')
    count+=1
   assert count>0
   o['toe5310_'+side]=count
   o.update_tag()
   print('forefoot',side,key,count,flush=True)

