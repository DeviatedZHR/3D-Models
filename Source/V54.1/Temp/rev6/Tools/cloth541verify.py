from pathlib import Path
import numpy as np,sys,bpy
R541=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R541.parent/'V53.16/Tools'))
import b16
bpy.ops.wm.open_mainfile(filepath=str(next((R541.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='A1');b16.activate(sc,171)
o=b16.ids(sc)
sys.path.insert(0,str(R541/'Tools'))
import yoke541
yoke541.apply(sc,o)
bpy.context.view_layer.update()


import cloth541,hashlib,json
cloth541.apply(sc,o)
bpy.ops.wm.save_as_mainfile(filepath=str(R541/'Temp/clothsaved.blend'),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(R541/'Temp/clothsaved.blend'),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='A1');b16.activate(sc,171)
o=b16.ids(sc)
data={}
for key in cloth541.KEYS:
 ob=o[key]
 m=ob.data.materials[0];raw=ob.data.uv_layers['KS_Textile541']
 assert all(n.image.packed_file for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
 assert m.node_tree.animation_data.drivers[0].driver.is_valid
 a=np.array([z.uv[:]for z in raw.data])
 assert np.array_equal(a,np.load(R541/'Temp'/('clothUV_'+key+'.npz'))['uv'])
 data[key]={'uv_pixels_mm':m['reference_ppm'],'chart_count':m['chart_count'],'pitch_mm':m['pitch_mm'],'driver':[],'frame_max_nonpositive':0,'frame_minimum_area':1.}
for w,d in [(640,1.8),(2186,1.8),(1024,.146)]:
 sc.render.resolution_percentage=100;sc.render.resolution_x=w;sc.render.resolution_y=w;sc.camera.data.ortho_scale=d
 sc.frame_set(171);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for key in cloth541.KEYS:
  m=o[key].evaluated_get(dg).data.materials[0]
  out=m.node_tree.nodes['相机采样 · 像素每毫米'].outputs[0].default_value
  data[key]['driver'].append([w,d,out])
 print('driver',data['Dress']['driver'][-1],flush=True)
for j in range(172):
 sc.frame_set(j);dg=bpy.context.evaluated_depsgraph_get()
 for k in cloth541.KEYS:
  m=o[k].evaluated_get(dg).data;m.calc_loop_triangles()
  a=np.empty((len(m.loops),2),'f');m.uv_layers['KS_Textile541'].data.foreach_get('uv',a.ravel())
  t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('loops',t.ravel())
  pts=a[t].astype('d');x,y=pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]
  size=.5*(x[:,0]*y[:,1]-x[:,1]*y[:,0])
  data[k]['frame_max_nonpositive']=max(data[k]['frame_max_nonpositive'],int(sum(size<=5e-12)))
  data[k]['frame_minimum_area']=min(data[k]['frame_minimum_area'],size.min())
 if j%20==0:print(j,[v['frame_max_nonpositive']for v in data.values()],flush=True)
(R541/'Audit/cloth541verify.json').write_text(json.dumps(data,indent=1),'utf8')

