import sys,bpy,json,math,numpy as np,runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
v=p.parents[1]/'v385'
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(v/'B.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
s.frame_set(740)
b=B['Properties_Character_Human']
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def xyz(z):return [round(float(x),1)for x in np.array(z)*1000]
ac=r.animation_data.action;bag=next(g for l in ac.layers for st in l.strips for g in st.channelbags)
fc=bag.fcurves.new(b.path_from_id()+'["ShoulderSticky.L"]',index=0)
gain=json.loads((p/'track.json').read_text())['L']['keyed']
for t in range(701,779):fc.keyframe_points.insert(t,float(gain.get(str(t),1.)))
sl=r.animation_data.action_slot;r.animation_data.action=None;r.animation_data.action=ac;r.animation_data.action_slot=sl
print('relief',runpy.run_path(str(p/'press.py'))['apply'](s),flush=True)
if False:print(runpy.run_path(str(p/'adapt.py'))['apply'](s,report=p/'track.json'),flush=True)
names=['35 · 肩缝','31 · 连肩长袖.L']
obs=[sel(n)for n in names]
edges=[np.array([e.vertices[:]for e in o.data.edges])for o in obs]
s.frame_set(701);Q=[P(o)for o in obs]
def leng(X,E):return np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)
for f in [740,750,760,735,745]:
 s.frame_set(f);print('frame',f)
 for o,E,Y in zip(obs,edges,Q):
  X=P(o)
  l=leng(Y,E);d=leng(X,E);ii=np.argsort(-(d+1)/(l+1))[:6]
  print(o.name,*[(int(i),E[i].tolist(),round(float(l[i]),2),round(float(d[i]),2))for i in ii],round(float((d-l).max()),2))
