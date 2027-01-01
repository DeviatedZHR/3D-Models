from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
F=[701,722,740,750,784,844,901,915,920,944,972,1000,1034,1056,1058,1065,1082,1093,1192,1244,1276]
def sample(path):
 global s
 s=load(path)
 obs=sorted([o for o in s.objects if o.type=='MESH' and (o.name.startswith(('31 ·','35 · 肩缝','银发 · 11','S_actor_endminf_face','手掌与前臂','双腿 ·','视频补件 · 白色三角肩章')))],key=lambda o:o.name)
 q=digest(s)
 data=[]
 for t in F:
  s.frame_set(t);data.append(np.vstack([P(o) for o in obs]))
  print('validating',t,flush=True)
 bpy.ops.file.report_missing_files()
 return q,np.array(data),[o.name for o in obs]
x,a,n=sample(v/args[0]);y,b,m=sample(v/args[1])
assert n==m and a.shape==b.shape
error=np.linalg.norm(a-b,axis=2)
out={'frames':F,'objects':n,'vertices_per_frame':len(a[0]),'max_world_mm':float(error.max()),'p99_world_mm':float(np.percentile(error,99)),'max_frame_mm':error.max(1).tolist(),'same_materials_pmx_images':x==y}
save('replay_verify',out)
print('REPLAY',out['max_world_mm'],out['same_materials_pmx_images'],flush=True)