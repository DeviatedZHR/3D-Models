"""Run Cycles frame sequence through the two native actions with persistent render data."""
from pathlib import Path
exec((Path(__file__).parent/'stage.py').read_text('utf8'))
view=args[3];assert view in ('face','full')
cam=bpy.data.objects[meta['cameras'][view]];s.camera=cam
r.resolution_x=9*detail;r.resolution_y=12*detail
s.use_preview_range=False
if tag.startswith('DW'):
 first=5400
 r.resolution_x=int(10.5*detail)
a,b=map(int,args[6:8])
s.frame_start=first+a;s.frame_end=first+b;s.frame_step=1
r.filepath=str(folder/(view+'####'));r.use_file_extension=True
def save_frame(sc,dg=None):
 f=sc.frame_current;i=f-first
 t=folder/(view+str(f)+'.png')
 assert sc.camera==cam and t.is_file()
 pos,ori,lens=meta['paths'][view][i]
 # render_write runs against the original scene, which may retain the first frame.
 # Verify against the evaluated camera path from a separate read of the .blend.
 info=dict(frame=f,i=i,name=t.stem,sha=hashlib.sha256(t.read_bytes()).hexdigest(),quality=detail,samples=ss,source=meta['sha256'],device=c.device,camera=[list(pos),list(ori),lens])
 t.with_suffix('.json').write_text(json.dumps(info),'utf8')
def light(sc,dg):
 if sc.name!=s.name:return
 pos=[]
 for k in ('0962','0964'):
  ob=obj(k).evaluated_get(dg)
  v=[ob.matrix_world@p.co for p in ob.data.vertices];z=min(u.z for u in v)
  vv=[u for u in v if u.z<z+.042];mid=sum(vv,Vector())/len(vv);pos.append(mid)
  shaders[k][0].default_value=(1.38*mid.x,.87*mid.y,0.)
  shaders[k][1].default_value=.31*math.exp(-max(z,0)/.038)
 mid=(pos[0]+pos[1])*.5
 shaders['position'].default_value=(1.02*(mid.x+.068),1.34*(mid.y+.095),0.)
if view=='full':bpy.app.handlers.frame_change_post.append(light)
bpy.app.handlers.render_write.append(save_frame)
s.frame_set(first+a);update()
print('init',list(cam.location),cam.data.lens,r.frame_path(frame=first+a),flush=True)
bpy.ops.render.render(animation=True,scene=s.name)
assert all((folder/(view+str(f)+'.json')).is_file() for f in range(first+a,first+b+1))
