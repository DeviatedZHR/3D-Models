from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/actions.py').read_text('utf8'))
def vec(p):return np.round(p,5).tolist()
for o in (src,ks):
 print(o.name,[(tr.name,[(t.action.name,t.frame_start,t.frame_end,t.extrapolation) for t in tr.strips]) for tr in o.animation_data.nla_tracks])
 for b in o.pose.bones:
  if o==src and (b.name not in '全ての親 センター 腰 下半身 左足 左ひざ 左足首 上半身 左つま先'.split()):continue
  if o==ks and b.name.endswith('.R') or any(w in b.name for w in ('Finger','Hair','V36','Silk','Tassel','Sleeve','UpperArm','Forearm','Scarf')):continue
  print(b.name,b.parent.name if b.parent else '',vec(b.bone.head_local),vec(b.head),vec(b.rotation_quaternion),[(c.type,c.subtarget if hasattr(c,'subtarget')else '')for c in b.constraints])
for o in s.objects:
 if o.type=='MESH' and not o.hide_render and o.name.startswith('K2 / 09'):
  print(o.name[:15],len(o.data.vertices),[m.name[:15] for m in o.modifiers], [v.name for v in o.vertex_groups][:14])
for id in ['0962','0964']:
 e=evaluate(obj(id));a=np.array([e.matrix_world@v.co for v in e.data.vertices]);print(id,vec(a.min(0)),vec(a.max(0)))
for f in [171,354,355,360]:
 s.frame_set(f)
 print('pose',f,[(n,vec(ks.pose.bones[n].head))for n in ['Root','DEF-Foot.L','DEF-Spine','DEF-Wrist.R']])
