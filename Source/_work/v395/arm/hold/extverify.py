"""Run after extras.py & applyext.py to evaluate primary elbow and cuff-skirt response on independent movements."""
from pathlib import Path
p=Path(__file__).resolve().parent
exec((p/'run.py').read_text('utf8').split('for name in (args[1:]')[0],globals())
def evaluate(name):
 old=json.loads((p/(name+'.json')).read_text('utf8'))
 src=old['summary'];f1=src['first'];f2=src['last']
 args.extend(['','',''])
 args[0]='arm/hold/pole_'+name
 sys.argv=['blender','--']+args
 loadsrc=(v/'install.py').read_text('utf8').replace("mod('lap/patch')['apply'](s)","") # master foot patch only exists for master sequence
 env=dict(__file__=str(v/'install.py'),__name__='hold')
 exec(loadsrc,env)
 s=env['s'];ac=s.objects['RIG_FEMEND'].animation_data.action
 A={str(k):[[float(t.co.x),float(t.co.y)]for t in c.keyframe_points]for k,c in keys(ac).items()if 'IK-Wrist.' in k[0] and 'location' in k[0]}
 (p/('hands_'+name+'.json')).write_text(json.dumps(A),'utf8')
 groups=env['install']('arm/hold/cage_'+name)
 s.frame_set(f1);bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p/('final_'+name+'.blend')),compress=True,relative_remap=False)
 # Reload persisted geometry with driver evaluation.
 bpy.ops.wm.open_mainfile(filepath=str(p/('final_'+name+'.blend')),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda m:m.name);bpy.context.window.scene=s
 sim=samples(s,f1,f2,name)
 raw=np.array([d['j']for d in old['B'].values()]);fit=np.array([d['j']for d in sim.values()])
 delta=np.linalg.norm(fit-raw,axis=2)
 joint=np.load(p/('pole_'+name+'.npy'))
 res=dict(src,D=report(sim),delta_max_mm=delta.max(0).round(5).tolist(),delta_avg_mm=delta.mean(0).round(5).tolist(),pole_peak_deg=np.abs(joint[:,:,3]).max(0).tolist(),pressure_groups=groups)
 print('Df',name,res['D'],flush=True)
 (p/('final_'+name+'.json')).write_text(json.dumps(dict(summary=res,B=old['B'],D=sim),default=float,indent=1,ensure_ascii=False),'utf8')
names=args[:] or ['turnleft','sit32','rise32','wavefull']
for name in names:evaluate(name)
