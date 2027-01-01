"""Use headless Blender on read-only source editions. Sample evaluated, original-order world meshes."""
import sys, json, bpy, numpy as np, hashlib,time
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder))
from tracks import *
base=folder.parents[1]/'V44'
out=folder.parent/'Scratch';out.mkdir(exist_ok=True)
mapping=json.loads((folder/'garment_names.json').read_bytes())
names=['Game_%04d'%k for k in (938,939,940,941,942,944,946,948,949,950,951,952,953,955,956)]
def points(x,dg):
 o=x.evaluated_get(dg);mesh=o.data
 a=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',a.ravel())
 M=np.asarray(o.matrix_world)
 return (a@M[:3,:3].T+M[:3,3]).astype('f')
def sample(game):
 tag='game'if game else'master'
 path=next(base.glob('*'+('游戏运行版' if game else '制作母版')+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 starts=extend(s,game)
 frames=[v for c,f in zip(clips,starts)for v in range(f,f+c['frames'])]
 obj=lambda n:s.objects[n if game else mapping[n]]
 wanted={k:obj(k)for k in names}
 collar=obj('Game_0947')
 ctrl=s.objects['V44 · 接触修正']
 assert ctrl['立领回折']==1.
 s.frame_set(frames[0]);dg=bpy.context.evaluated_depsgraph_get()
 geom={k:(len(o.data.vertices),len(points(o,dg)),[(m.name,m.type)for m in o.modifiers if m.show_viewport]) for k,o in wanted.items()}
 print(tag,geom,flush=True)
 sample={n:np.empty((len(frames),v[1],3),'f') for n,v in geom.items()}
 record={'topology':geom,'source':path.name,'frames':len(frames),'clips':starts,'collar':[]}
 t0=time.monotonic()
 for j,f in enumerate(frames):
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  for n,o in wanted.items():sample[n][j]=points(o,dg)
  if j%100==0:
   print(tag,j,f,time.monotonic()-t0,flush=True)
  if f in starts or f in [a+c['frames']//2 for a,c in zip(starts,clips)]:
   v=points(collar,dg)
   ctrl['立领回折']=0.;ctrl.update_tag();bpy.context.view_layer.update()
   d=np.linalg.norm(v-points(collar,dg),axis=1)*1000
   residual=max(float(np.max(np.linalg.norm(sample[k][j]-points(o,dg),axis=1)))*1000 for k,o in wanted.items())
   record['collar'].append(dict(frame=f,peak_mm=float(d.max()),affected=int((d>.001).sum()),others_peak_mm=residual))
   ctrl['立领回折']=1.;ctrl.update_tag();bpy.context.view_layer.update()
 assert all(np.isfinite(a).all()for a in sample.values())
 np.savez(out/('base_'+tag+'.npz'),**sample)
 record['sha256']={k:hashlib.sha256(v.tobytes()).hexdigest()for k,v in sample.items()}
 (folder/('base_'+tag+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=1),'utf8')
 print('DONE',tag,flush=True)
for key in ('game','master'):
 if '--' not in sys.argv or key in sys.argv:sample(key=='game')
