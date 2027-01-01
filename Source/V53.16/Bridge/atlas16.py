"""Local unfolding and packing. Blender/numpy; all output is additional non-rendering UV data."""
import bpy,math,numpy as np,sys,time,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def key(o):return 'Waist' if o.get('waist13') else o.get('id524',o.get('id523','')) or o.name
def objects(s):
 bpy.context.window.scene=s;s.frame_set(171);dg=bpy.context.evaluated_depsgraph_get()
 return sorted([ob for ob in s.objects if ob.type=='MESH' and not ob.hide_render and len(ob.evaluated_get(dg).data.polygons)],key=key)
def arrays(m):
 p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
 vi=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',vi)
 ln=np.empty(len(m.polygons),'i');m.polygons.foreach_get('loop_total',ln)
 return p,vi,ln
def unwrap(objs):
 sc=bpy.context.window.scene;tmp=bpy.data.scenes.new('UV16 temporary atlas');bpy.context.window.scene=tmp
 m=bpy.data.meshes.new('KS16 UV unwrap');ob=bpy.data.objects.new('UV16',m)
 tmp.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 vs=[];ii=[];nn=[];ids={};off=0
 for o in objs:
  p,vi,n=arrays(o.data)
  M=np.array(o.matrix_world);vs.append((p@M[:3,:3].T+M[:3,3])*1000);ii.append(vi+off);nn.append(n);off+=len(p)
  ids[key(o)]=len(vi)
 t=time.monotonic()
 try:
  pos=np.vstack(vs);ind=np.concatenate(ii);num=np.concatenate(nn)
  m.vertices.add(len(pos));m.vertices.foreach_set('co',pos.astype('f').ravel())
  m.loops.add(len(ind));m.loops.foreach_set('vertex_index',ind)
  m.polygons.add(len(num));m.polygons.foreach_set('loop_start',(np.cumsum(num)-num).astype('i'))
  m.update(calc_edges=True)
  m.uv_layers.new(name='KS_Bake16')
  print('start',len(pos),len(ind),len(num),round(time.monotonic()-t,2),flush=True)
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
  bpy.ops.uv.smart_project(angle_limit=1.04,island_margin=.00035,area_weight=.15,correct_aspect=False,scale_to_bounds=False)
  bpy.ops.object.mode_set(mode='OBJECT')
  uv=np.empty((len(ind),2),'f');m.uv_layers.active.data.foreach_get('uv',uv.ravel())
  vi=np.empty(len(ind),'i');m.loops.foreach_get('vertex_index',vi)
  assert (vi==ind).all()
  print('done',uv.min(),uv.max(),round(time.monotonic()-t,2),flush=True)
  out={};a=0
  for k,sz in ids.items():out[k]=uv[a:a+sz].copy();a+=sz
  return out
 finally:
  bpy.context.window.scene=sc
  bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(m);bpy.data.scenes.remove(tmp)
if __name__=='__main__':
 p=next((root.parent/'V53.15/Blender').glob('*.blend'));bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
 s=next(s for s in bpy.data.scenes if s.get('trial')=='C1')
 objs=objects(s)
 out=unwrap(objs)
 np.savez(root/'Temp/uvatlas.npz',**out)
