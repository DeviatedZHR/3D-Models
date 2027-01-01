import bpy,numpy as np,sys,hashlib,json,gzip
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
file=base.parent/'master.blend'
if '--' in sys.argv and '--use-v34' in sys.argv[sys.argv.index('--')+1:]:file=base.parents[1]/'v34/master.blend'
digest=hashlib.sha256(file.read_bytes()).hexdigest()
print('Source',file,digest)
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute and not bpy.app.online_access
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
sc=min(bpy.data.scenes,key=lambda s:s.name)
assert sc.name.startswith('01')
bpy.context.window.scene=sc
for drop in list(bpy.data.scenes):
 if drop!=sc:bpy.data.scenes.remove(drop)
bpy.data.orphans_purge(do_recursive=True)
def valid(o):
 return o.type in ('MESH','CURVE','SURFACE') and not any(c.hide_render for c in o.users_collection) and not o.hide_render and not o.name.startswith(('WGT','27H','27A','29H','29 · 裁片路径'))
for o in sc.objects:
 if not valid(o):continue
 for m in o.modifiers:
  m.show_viewport=m.show_render
  if m.type=='SUBSURF':m.levels=m.render_levels
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def data(seq,key,width,dtype='f'):
 a=np.empty((len(seq),width),dtype=dtype)
 seq.foreach_get(key,a.ravel());return a
def norm(a):
 return a/np.maximum(1.e-10,np.linalg.norm(a,axis=1))[:,None]
def gamma(a):
 return np.where(a<.0031308,12.92*a,1.055*np.maximum(0,a)**(1/2.4)-.055)

