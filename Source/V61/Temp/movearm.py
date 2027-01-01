from pathlib import Path
exec(Path('V61/Tools/base.py').read_text('utf8'))
exec(tool('mesh'));exec(tool('move61'))
m=install_move61()
A=src.pose.bones
sn=src.animation_data.nla_tracks[-1].strips[0]
curves=sn.action.layers[0].strips[0].channelbag(sn.action_slot).fcurves
saved={n:[c for c in curves if c.data_path==A[n].path_from_id('rotation_quaternion')]for n in ['左肩','左腕','左ひじ','左手捩','左手首']}
for n,c in saved.items():assert len(c)==4,n
raw={n:np.array([[v.co.y for v in c.keyframe_points]for c in l]).T for n,l in saved.items()}
p=Quaternion
for g,j,h in [(1,1,1),(.5,1,1),(1,.5,1),(.45,.45,1),(1,1,.86),(.3,.3,.92),(0.,0.,1.)]:
 for n,v in {'左手捩':g,'左手首':j,'左ひじ':h}.items():
  a=np.array([tuple(p().slerp(p(q),v)) for q in raw[n]])
  for c,r in zip(saved[n],a.T):
   c.keyframe_points.foreach_set('co',np.column_stack((np.arange(len(r)),r)).astype('f').ravel());c.update()
 sn.action.update_tag();src.update_tag()
 out=[]
 for i in [105,110,125,143,165,180,190,197]:
  sample(first+i)
  w=bvh(*surface('0935'));hits=[len(w.overlap(bvh(*surface(k))))for k in ['0938','0941']]
  out.append(hits)
 print(g,j,h,out,flush=True)
