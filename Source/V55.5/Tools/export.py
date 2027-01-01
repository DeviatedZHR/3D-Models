from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/actions.py').read_text('utf8'))
from collections import Counter
print(Counter((o.type,(o.parent.name if o.parent else None))for o in s.objects).most_common(24))
for o in s.objects:
 if (not o.parent and o.type not in ('MESH','CAMERA'))or(o.type=='MESH' and ('裙' in o.name or '094' in o.name or o.name.startswith('K2 / 09'))) :
  print(o.name, o.type, o.parent and o.parent.name, 'constraints', [c.type for c in o.constraints], 'scenes',len(o.users_scene))
for n in ['V36-Rigid-Foot.L','DEF-Foot.L','DEF-Toes.L','DEF-Spine','Root']:
 b=ks.pose.bones[n];print(n,b.parent and b.parent.name,[c.type for c in b.constraints],b.matrix)
print('control',src.pose.bones['RT537.Root'].parent.name)
for id in ['0962','0964']:
 ob=obj(id);m=evaluate(ob);print(id,[(g.name,sum(vg.weight for v in ob.data.vertices for vg in v.groups if vg.group==g.index))for g in ob.vertex_groups])
D={}
for suf,id in [('L','0962'),('R','0964')]:
 ob=evaluate(obj(id));ankle=ks.pose.bones['DEF-Foot.'+suf].head
 D['sole'+suf]=np.array([ob.matrix_world@v.co-ankle for v in ob.data.vertices])
 D['leg'+suf]=np.array([ks.pose.bones['DEF-'+n+'.'+suf].head for n in ['Thigh_1','Knee_1','Foot','Toes']])
np.savez(base/'Tools/rig.npz',**D)
