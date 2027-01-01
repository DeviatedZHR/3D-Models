from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
s=load(v.parent/'v395/approved.blend')
at(1)
for o in sorted(s.objects,key=lambda o:o.name):
 if o.type!='MESH' or not o.name.startswith(('31 ·','手掌','双腿','35 ·','38 ·','肩颈','主体')):continue
 X=P(o)
 print(o.name,len(o.data.vertices),len(X),','.join(m.type+str(int(m.show_viewport))for m in o.modifiers),X.min(0).round(1),X.max(0).round(1),len(o.data.shape_keys.key_blocks)if o.data.shape_keys else 0,flush=True)
print('rig',np.array(sel('RIG_FEMEND').matrix_world))
for x in ['阔口袖筒.L','钴蓝','挂颈内裙','连肩长袖.L','左叶','蓝缎']:
 o=sel('31 · '+x);print(x,np.array(o.matrix_world),[g.name for g in o.vertex_groups if g.index in {t.group for vtx in o.data.vertices for t in vtx.groups if t.weight>0.01}][:40],flush=True)

