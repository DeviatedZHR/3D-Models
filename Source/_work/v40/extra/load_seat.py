"""Rebuild the V39.6 independent CMU 14_32 test fixture in memory.
No primary scene cache. Secondary clip data only."""
from pathlib import Path
import runpy,bpy,json,numpy as np,sys
P=Path(__file__).resolve().parent;g=P.parents[1]/'v396'
code=(g/'palm/seat32.py').read_text('utf8')
ctx={'__name__':'seat_input','__file__':str(g/'palm/seat32.py')}
exec(code[:code.index('q=mod(\'seat\'')],ctx)
s=ctx['s'];a=ctx['a'];b=ctx['b']
runpy.run_path(str(g/'palm/final.py'))['anim'](s,a,np.load(g/'palm/sit32_lap_only.npz')['q'])
B=s.objects['RIG_FEMEND'].pose.bones
O=[next(o for o in s.objects if o.name.startswith(k))for k in ('手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 挂颈内裙','31 · 侧裙','31 · 钴蓝')]
geo=runpy.run_path(str(P/'drive.py'))['geo'];s.frame_set(a);dg=bpy.context.evaluated_depsgraph_get()
def F(o):
 e=o.evaluated_get(dg);t=e.data.loop_triangles;arr=np.empty((len(t),3),'i');t.foreach_get('vertices',arr.ravel());return arr
Tris=[F(o)for o in O];N=np.cumsum([0]+[len(geo(o))for o in O]);X=[];M=[]
for t in range(a,b+1):
 s.frame_set(t);X.append(np.vstack([geo(o)for o in O]));M.append(np.array([np.array(B[bone+'.'+h].matrix)for bone in ['Wrist','Thigh','Forearm','Knee']for h in 'LR']))
assert len(M)==54
np.savez(P/'lapbase.npz',X=np.array(X,'f'),N=N,M=M,**{f'F{i}':T for i,T in enumerate(Tris)})
s.frame_set(911);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'lapbase.blend'),compress=True,relative_remap=False)
print('seat ready',flush=True)
