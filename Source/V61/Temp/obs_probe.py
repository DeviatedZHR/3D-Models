from pathlib import Path
__file__=str(Path('V61/Tools/base.py').resolve())
exec(Path(__file__).read_text('utf8'))
exec(tool('mesh'))
from collections import Counter
from mathutils.bvhtree import BVHTree
def lp(k):
 ad=k.animation_data;return [(s.frame_start,s.frame_end,s.action.name,s.scale,s.action_frame_start,s.action_frame_end)for t in ad.nla_tracks for s in t.strips if s.frame_start<=3890<=s.frame_end or s.frame_start<=5505<=s.frame_end]
for ob in bpy.data.all_ids:
 if not getattr(ob,'animation_data',None):continue
 q=lp(ob)
 if q:print(ob.name,q)
for t in ks.animation_data.nla_tracks:
 for st in t.strips:
  if st.frame_start<=3890<=st.frame_end or st.frame_start<=5505<=st.frame_end:
   f=st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves
   print(st.action.name,Counter(a.data_path.split('"')[1].split('_')[0] for a in f));print('sample',[(a.data_path,round(a.evaluate(45),4)) for a in list(f)[:6]])
d=dict(np.load('V58/Tools/fold.npz'));print('keys',list(d))
for k in ['thighL','thighR','pel','drop','root','balance']:
 v=d[k];print(k,v.shape,v[45])
def pose(f):
 s.frame_set(int(f),subframe=f-int(f));update()
 r=evaluate(ks);B=r.pose.bones
 arm=np.asarray([np.array(o.matrix)for o in B])
 legs=np.array([(B['DEF-Thigh_2.'+l].tail-B['DEF-Thigh_1.'+l].head).normalized()for l in 'LR'])
 phase=np.mean(np.arctan2(-legs[:,1],-legs[:,2]))
 g=next(m.node_group for m in get('Dress').modifiers if m.name.startswith('Q1 · 步幅'))
 load=next(n for n in g.nodes if n.label=='侧向负荷').inputs[0].default_value
 return arm,phase,load
for i in [0,10,15,20,25,30,35,40,45,50,55,60,65,70,75,85,90,95]:
 a,x,v=pose(3834+i);b,y,w=pose(5469+i*.8)
 legs=np.stack([d['thighL'][i],d['thighR'][i]])
 z=np.mean(np.arctan2(-legs[:,1],-legs[:,2]))
 dev=np.abs(a-b).max((1,2));bone=[o.name for o in ks.pose.bones];chg=[(bone[j],round(float(dev[j]),4))for j in dev.argsort()[::-1] if dev[j]>.001]
 print(i,round(x,4),round(y,4),round(z,4),round(v,3),round(w,3),len(chg),chg[:4],flush=True)
