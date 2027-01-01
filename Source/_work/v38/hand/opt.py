import bpy,sys,numpy as np,runpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Euler,Vector
from math import radians as d
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parents[1]/'v37/master.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones;h=O['手掌与前臂.L']
def pos(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=e.data
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 W=np.array(e.matrix_world)
 return (pp@W[:3,:3].T+W[:3,3])*1000
def faces(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [f.vertices[:]for f in e.data.loop_triangles]
def local(X):
 W=np.array((R.matrix_world@B['DEF-Wrist.L'].matrix).inverted())
 return X@W[:3,:3].T+W[:3,3]*1e3
s.frame_set(1);X=pos(h);L=local(X);tris=np.asarray(faces(h))
edges=np.unique(np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1),axis=0)
def lengths(X):return np.linalg.norm(X[edges[:,0]]-X[edges[:,1]],axis=1)
edges=edges[(np.abs(L[edges,1]-4)<28).all(1)&(lengths(X)>.50)]
L0=lengths(X)
def ratios(P):
 d=lengths(P)/L0
 return np.percentile(d,[0,1,5,50,95,99,100]).round(4).tolist()
arms=[o for o in s.objects if '31 ·' in o.name and ('袖' in o.name or '箍' in o.name) and o.type=='MESH']
sample=[1,25,55,85,109,123,137,145,149,161,169,191,385]
a={}
for i in sample:
 s.frame_set(i);a[i]=pos(h)
s.frame_set(1)
act=runpy.run_path(str(v/'apply.py'));rep=act['apply'](s);act['key_fist'](s,149)
mod=h.modifiers[-2];mod.driver_remove('factor')
for frame in [137,25,85,149,161]:
 s.frame_set(frame);p=pos(h);D=[]
 for st in ['SIMPLE','LENGTH_WEIGHTED']:
  for iter in [2,4,7]:
   for scale in [.6,.75,.85,.95,1.,1.15]:
    for factor in [.2,.45,.65]:
     mod.smooth_type=st;mod.iterations=iter;mod.scale=scale;mod.factor=factor
     bpy.context.view_layer.update()
     pr=ratios(pos(h));D.append([pr,st,iter,factor,scale])
 old=ratios(a[frame])
 print(frame,'old',old,flush=True)
 loss=lambda r:sum(abs(t-1) for t in r[0])
 print('top',sorted(D,key=loss)[:4],flush=True)
 (v/f'f{frame}.json').write_text(json.dumps(D))
