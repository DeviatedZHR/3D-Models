from pathlib import Path
import numpy as np,sys,bpy
R541=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R541.parent/'V53.16/Tools'))
import b16
sys.path.insert(0,str(R541/'Tools'))
import cloth541,hashlib,json
out=next((R541/'Blender').glob('*.blend'))
digest=hashlib.sha256(out.read_bytes()).hexdigest()
print('official readback',digest,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='B1');b16.activate(sc,171)
o=b16.ids(sc)
import roll541,cloth541roll
roll541.apply(sc,o);bpy.context.view_layer.update();cloth541roll.apply(sc,o);bpy.context.view_layer.update()
data={}
for key in cloth541.KEYS:
 ob=o[key]
 if key!='0937':
  assert ob.data.attributes.get('KS541_Grain') and ob.data.attributes.get('KS541_Direction')
  fromfile=np.load(R541/'Temp'/f'clothFlow_{key}.npz')
  for ky,sock,field in [('KS541_Grain','vector','attribute'),('KS541_Direction','value','angle')]:
   b=np.empty_like(fromfile[field]);ob.data.attributes[ky].data.foreach_get(sock,b.ravel()); assert np.array_equal(b,fromfile[field])
 m=ob.data.materials[0];raw=ob.data.uv_layers['KS_Textile541']
 assert all(n.image.packed_file for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
 assert m.node_tree.animation_data.drivers[0].driver.is_valid
 a=np.array([z.uv[:]for z in raw.data])
 chartkey=m.get('KS541_atlas',key)
 atlas=np.load(R541/'Temp'/('clothUV_'+chartkey+'.npz'))
 assert np.array_equal(a,atlas['uv'])
 assert int(atlas['charts'])==m['chart_count']
 assert float(atlas['ppm'])==m['reference_ppm']
 assert np.isclose(m.node_tree.nodes['物理密度 · 64 根纱线'].inputs['Scale'].default_value,float(atlas['res'])/(float(atlas['ppm'])*64*m['pitch_mm']))
 data[key]={'atlas_tag':chartkey,'uv_pixels_mm':m['reference_ppm'],'chart_count':m['chart_count'],'pitch_mm':m['pitch_mm'],'driver':[],'grain_field':key!='0937','frame_max_nonpositive':0,'frame_minimum_area':1.}
for w,d in [(640,1.8),(2186,1.8),(1024,.146)]:
 sc.render.resolution_percentage=100;sc.render.resolution_x=w;sc.render.resolution_y=w;sc.camera.data.ortho_scale=d
 sc.frame_set(171);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for key in cloth541.KEYS:
  m=o[key].evaluated_get(dg).data.materials[0]
  driver_read=m.node_tree.nodes['相机采样 · 像素每毫米'].outputs[0].default_value
  data[key]['driver'].append([w,d,driver_read])
 print('driver',data['Dress']['driver'][-1],flush=True)
roll=[]
for j in (0,37,130,150,160,165,171):
 sc.frame_set(j);dg=bpy.context.evaluated_depsgraph_get()
 for k in cloth541.KEYS:
  m=o[k].evaluated_get(dg).data;m.calc_loop_triangles()
  a=np.empty((len(m.loops),2),'f');m.uv_layers['KS_Textile541'].data.foreach_get('uv',a.ravel())
  t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('loops',t.ravel())
  pts=a[t].astype('d');x,y=pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]
  size=.5*(x[:,0]*y[:,1]-x[:,1]*y[:,0])
  data[k]['frame_max_nonpositive']=max(data[k]['frame_max_nonpositive'],int(sum(size<=5e-12)))
  data[k]['frame_minimum_area']=min(data[k]['frame_minimum_area'],size.min())
  if k=='0937':
   ev=o[k].evaluated_get(dg)
   vi=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',vi)
   co=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',co.ravel())
   p=(co.astype('d')@np.asarray(ev.matrix_world)[:3,:3].T*1000)[vi[t]]
   dp=np.linalg.norm(p-np.roll(p,1,1),axis=2)
   du=np.linalg.norm(pts-np.roll(pts,1,1),axis=2)*(1024/data[k]['uv_pixels_mm'])
   assert np.min(dp)>1.e-9
   sv=du/dp
   b=.5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
   i=np.argsort(sv.ravel());w=np.cumsum(np.repeat(b,3)[i]);w/=w[-1]
   roll.append(dict(frame=j,edge_scale_by_area=np.interp([0,.01,.05,.5,.95,.99,1],w,sv.ravel()[i]).round(6).tolist(),area_pct_any_edge_half_or_double=round(float(b[((sv<.5)|(sv>2.)).any(1)].sum()/b.sum()*100),6)))
 if j%20==0:print(j,[v['frame_max_nonpositive']for v in data.values()],flush=True)
assert digest==hashlib.sha256(out.read_bytes()).hexdigest()
data['sha256']=digest
(R541/'Temp/clothPreRollfinal.json').write_text(json.dumps(data,indent=1),'utf8')
(R541/'Temp/clothPreRollrollframes.json').write_text(json.dumps(dict(sha256=digest,atlas=data['0937']['atlas_tag'],measurement='Per frame lapel nominal yarn space edge length / current physical edge length, area-weighted quantiles p0,1,5,50,95,99,100. Extremes are single edges. UV remains fixed as physical cloth bends.',frames=roll),indent=1),'utf8')
