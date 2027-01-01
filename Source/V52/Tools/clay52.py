"""Paired V51.2 E2 / V52 neutral studio. Run with Blender background, -t 4. 
For verification run python -B -X utf8 V52/Tools/clay52.py --qa from the project.
"""
from pathlib import Path
import sys, json, math, hashlib
import numpy as np
sys.dont_write_bytecode=True
d=Path(__file__).resolve().parents[1]
old=d.parent/'V51.2';review=d/'Review';audit=d/'Audit/clay.json'
src=old/'Blender/V51.2-四组试衣.blend'
fits=[old/'Temp/fit-E2.npz',d/'Fit/fit-V52.npz']
trims=[d/'Trim/trims.npz',d/'Trim/inner.npz']
angles=[0,35,90,135,180,-135,-90,-35]
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
read=lambda path:json.loads(path.read_bytes())
save=lambda q:audit.write_text(json.dumps(q,ensure_ascii=False,indent=1),'utf8')
metadata=lambda:{path.relative_to(d.parent).as_posix():sha(path) for path in [src]+fits+trims}
def verify():
 from PIL import Image
 report=read(audit)
 assert metadata()==report['sources'] and report['complete']
 tests={}
 for a in angles:
  f=review/f'clay-{a}.webp'
  im=Image.open(f)
  assert im.format=='WEBP' and im.mode=='RGBA' and im.size==(1632,1116)
  left,right=np.hsplit(np.asarray(im.getchannel('A'))>127,2)
  base=np.hsplit(np.asarray(Image.open(old/f'Review/coat-{a}.webp').getchannel('A'))>127,4)[2]
  boxes=[]
  for m in [left,right]:
   y,x=np.nonzero(m)
   box=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
   assert min(box)>0 and box[2]<816 and box[3]<1116 and box[3]-box[1]>990
   boxes.append(box)
  refdiff=float(np.sum(base!=left)/np.sum(base))
  assert refdiff<.012,(a,refdiff)
  delta=int(np.sum(left!=right))
  assert delta>100,(a,delta)
  tests[str(a)]=dict(sha256=sha(f),bbox=boxes,E2_vs_previous_fraction=refdiff,changed_mask_pixels=delta)
  print(f.name,boxes,round(refdiff,5),delta)
  if a==0:
   cuts={}
   for k,mask in [('E2',left),('V52',right)]:
    def width(row):
     assert mask[row,407] and mask[row,408]
     return int(np.argmin(mask[row,408:])+np.argmin(mask[row,407::-1]))
    minimum,top=min((width(j),j) for j in range(361,410))
    cuts[k]=dict(min_px=minimum,first_row=top,mean_px_400_418=round(float(np.mean([width(j)for j in range(400,419)])),3))
   report['waist']=dict(method='Front central alpha run above 127, zero-based rows 361 to 409, mean from 400 to 418 inclusive. Width in pixels.',**cuts)
 assert len({item['sha256']for item in tests.values()})==8
 report['qa']=tests;save(report)
def build_and_render():
 import bpy
 opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 assert sha(src)==read(old/'Audit/studio.json')['sha256']
 assert sha(fits[0])==read(old/'Audit/design.json')['E2']['sha256']
 assert sha(fits[1])=='58958e711ee40ac50161d58f7547e4dcf3257431efa4e069a43b2c9a30999894'
 report=dict(sources=metadata(),order=['E2','V52'],blender=bpy.app.version_string,complete=False)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 sc=next(s for s in bpy.data.scenes if s.name.startswith('01'))
 bpy.context.window.scene=sc
 roots=sorted([o for o in sc.objects if o.type=='EMPTY'],key=lambda o:o.location.x)
 assert len(roots)==4
 for inactive in roots[:2]:inactive.users_collection[0].hide_render=True
 left,right=roots[2:];assert 'E2' in left.name
 left.location.x=-.68;right.location.x=.68
 def children(root):
  return {int(o.name.split(' / ')[-1]):o for o in root.children}
 def coords(m):
  a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel());return a
 control=children(left);subject=children(right)
 assert len(subject)==127 and set(control)==set(subject)
 E,V=[dict(np.load(p))for p in fits]
 assert len(E)==128 and set(E)==set(V) and all(np.isfinite(v).all() for v in V.values())
 # Discard the alternate figure in the right lane, cloning every E2 mesh.
 report['changes']=[]
 for i,obj in subject.items():
  key=f'Game_{i:04d}';base=control[i].data
  assert np.array_equal(coords(base),E[key])
  obj.data=base
  if not np.array_equal(E[key],V[key]):
   obj.data=base.copy();obj.data.name='V52 / '+key
   obj.data.vertices.foreach_set('co',V[key].astype('f').ravel());obj.data.update()
   report['changes'].append(i)
  assert np.array_equal(coords(obj.data),V[key])
 assert 972 not in report['changes']
 # Distinct neutral materials preserve the structural joins and metallic edge breaks.
 def shade(tag,rgb):
  mat=bpy.data.materials.new('V52 / '+tag);mat.diffuse_color=(*rgb,1.);mat.use_nodes=True
  tree=mat.node_tree;tree.nodes.clear()
  node=tree.nodes.new('ShaderNodeBsdfDiffuse');node.inputs[0].default_value=(*rgb,1.)
  tree.links.new(node.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
  return mat
 colors=[(.20,.238,.285),(.80,.824,.841),(.693,.74,.784),(.74,.759,.795),(.54,.541,.556),(.484,.551,.607),(.336,.393,.445)]
 materials=[shade(str(j),rgb)for j,rgb in enumerate(colors)]
 report['detail']={}
 for pth in trims:
  with np.load(pth)as ar:
   keys=[t[:-2] for t in ar.files if t.endswith('_p')]
   assert keys
   for name in keys:
    v,f,j=[ar[name+'_'+key]for key in ('p','f','m')]
    assert not name in report['detail'] and j.max()<len(colors) and len(j)==len(f)
    me=bpy.data.meshes.new('V52 / '+name)
    me.from_pydata(v.tolist(),[],f.tolist())
    for mat in materials:me.materials.append(mat)
    me.polygons.foreach_set('material_index',j.astype('i').ravel())
    me.polygons.foreach_set('use_smooth',np.full(len(f),not name.startswith('Point'),bool))
    me.update()
    obj=bpy.data.objects.new('V52 / '+name,me)
    sc.collection.objects.link(obj);obj.parent=right
    assert np.array_equal(coords(me),v.astype('f'))
    report['detail'][name]=dict(vertices=len(v),polygons=len(f),archive=pth.name)
 assert len(report['detail'])>9
 sc.render.engine='CYCLES'
 sc.render.resolution_x=1632;sc.render.resolution_y=1116
 sc.render.resolution_percentage=100;sc.camera.data.ortho_scale=2.72
 assert sc.camera.data.type=='ORTHO' and abs(sc.camera.location.z-.876)<1.e-6
 assert abs(sc.camera.rotation_euler.x-math.pi/2)<1.e-6 and np.linalg.norm(np.asarray(sc.camera.location)[:2]-np.array([0,-8]))<1.e-6
 sc.render.film_transparent=True
 sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1.
 sc.render.use_persistent_data=True
 sc.cycles.samples=6;sc.cycles.use_denoising=True
 sc.render.image_settings.file_format='WEBP';sc.render.image_settings.quality=96;sc.render.image_settings.color_mode='RGBA'
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX';pref.refresh_devices()
 for device in pref.devices:device.use=device.type=='OPTIX'
 gpu=[device.name for device in pref.devices if device.use]
 assert gpu,'No OptiX device'
 sc.cycles.device='GPU'
 report.update(devices=gpu,camera_z_m=.876,pixels_per_mm=.6,samples=6,prior_objects=len(control),angles=angles)
 print('Ready',report,flush=True)
 for a in angles:
  path=review/f'clay-{a}.webp'
  if 'resume' in opts and path.exists() and path.stat().st_size>2000:continue
  for o in (left,right):o.rotation_euler.z=-math.radians(a)
  sc.render.filepath=str(path)
  bpy.context.view_layer.update()
  assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=sc.name)
  assert path.exists() and path.stat().st_size>2000
  print('Rendered',path.name,flush=True)
 assert report['sources']==metadata()
 report['complete']=True
 save(report)
if __name__=='__main__':
 if '--qa' in sys.argv:verify()
 else:build_and_render()

