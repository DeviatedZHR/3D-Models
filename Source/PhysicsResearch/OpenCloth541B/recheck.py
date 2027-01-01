from pathlib import Path
import bpy,numpy as np,hashlib,sys,json
root=Path(__file__).resolve().parent
def sig(p):
 sha=hashlib.sha256(p.read_bytes()).hexdigest()
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 s=next(s for s in bpy.data.scenes if s.get('trial')=='B1')
 bpy.context.window.scene=s
 names={'out':'K2 / 0940.','in':'B1 / Dress','body':'K2 / 0972.','short':'K2 / 0973.','side':'K2 / Cascade.','turn':'K2 / Turn.','mid':'K2 / Middle.','flap':'K2 / 0953.'}
 names.update({u:'K2 / '+u+'.'for u in '0938 0939 0937 0943 0941 0942 0948 0949 0950 0952 0954 0958 0000 0009 0010'.split()})
 objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
 objects['rim']=next(o for o in s.objects if '白裙折边'in o.name)
 objects['facing']=next(o for o in s.objects if 'Facing'in o.name)
 dest=root/'Temp'
 dest.mkdir(exist_ok=True)
 print('PROJECT',bpy.app.version_string,s.name,s.render.fps,sha)
 def read(o,dg):
  e=o.evaluated_get(dg);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());t=np.array(e.matrix_world);v=(p@t[:3,:3].T+t[:3,3])*1000
  f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
  a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
  return v.astype('f'),f,hashlib.sha256(a.tobytes()).hexdigest()[:12]
 
 import sys,json
 sys.path.insert(0,str(root))
 h=hashlib.sha256()
 assert s['SourceSHA256']=='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
 for fr in range(172):
  s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
  for k in ['out','in','rim','side','mid','0948','0950','0938','0939','0943','0009','0010','body']:
   v,f,order=read(objects[k],dg);h.update(v.tobytes());h.update(f.tobytes());h.update(order.encode())
 return h.hexdigest()
a=sig(next(root.glob('*-T3.blend')));print(a,flush=True)
b=sig(next((root/'Temp/rebuild').glob('*-rebuild.blend')));print(b,flush=True)
assert a==b
(root/'Results'/'recreated.json').write_text(json.dumps(dict(frames=172,objects=13,evaluated_meshes=a,pass_rebuild=True)))