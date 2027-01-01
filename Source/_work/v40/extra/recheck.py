from pathlib import Path
import numpy as np,sys,json,bpy,runpy
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;g=p.parents[1]/'v396';rig=runpy.run_path(str(p/'drive.py'))
a,b=911,964
arg=sys.argv[sys.argv.index('--')+1:];tag=arg[0];q=np.load(p/(tag+'.npz'))['q']
bpy.ops.wm.open_mainfile(filepath=str(p/'lapbase.blend' if (p/'lapbase.blend').exists() else p/'seat_fixture.blend'),load_ui=False,use_scripts=False);s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(a)
mod=runpy.run_path(str(g/'palm/final.py'))
mod['anim'](s,a,q)
dg=bpy.context.evaluated_depsgraph_get();B=s.objects['RIG_FEMEND'].pose.bones;zones=np.load(g/'palm/zone_ref.npy')
O=[next(o for o in s.objects if o.name.startswith(k))for k in ('手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 挂颈内裙','31 · 侧裙','31 · 钴蓝')]
geo=rig['geo'];tri=np.load(p/'lapbase.npz')
F=[tri[f'F{i}'].tolist()for i in range(7)]
out=[];M=[];v=[]
for f in range(a,b+1):
 s.frame_set(f);M.append(np.array([np.array(B['Wrist.'+h].matrix)for h in 'LR']))
 if 'full' not in arg and np.max(abs(q[f-a]))<.00001:continue
 X=[geo(o)for o in O];t=[BVHTree.FromPolygons(x.tolist(),F[i],all_triangles=True)for i,x in enumerate(X)];d={'frame':f,'mutual':len(t[0].overlap(t[1]))}
 for i,h in enumerate('LR'):
  ids=np.flatnonzero(zones[i]<7)[::1 if 'full'in arg else 4];z=zones[i,ids];pts=X[i][ids].tolist()
  dist=np.array([[tr.find_nearest(x)[3]for x in pts]for tr in t[4:]]).min(0)
  d[h]={'hits':[len(t[i].overlap(tt))for tt in t[2:]],'gap':[[round(float(np.min(dist[z==u])),3),round(float(np.percentile(dist[z==u],10)),3),round(float(np.mean(dist[z==u]<5)),4)]for u in range(7)]}
 out.append(d);v.append(np.stack(X[:2]))
 print(f,d['mutual'],' '.join(f"{k}{d[k]['hits']} "+str(np.array(d[k]['gap'])[:,0].round(1)) for k in 'LR'),flush=True)
np.savez(p/(tag+'_state.npz'),M=M,X=np.array(v,'f'),T=[r['frame']for r in out])
rig['emit']('score_'+tag,out)
if 'full'in arg:
 rig['dump'](s,a,b,'sit')
 bpy.context.preferences.filepaths.save_version=0;s.frame_set(a)
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'lap.blend'),compress=True,relative_remap=False)

