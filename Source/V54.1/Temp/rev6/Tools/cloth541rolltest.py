from pathlib import Path
import numpy as np,sys,bpy
R541=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R541.parent/'V53.16/Tools'))
import b16
bpy.ops.wm.open_mainfile(filepath=str(next((R541/'Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='B1');b16.activate(sc,171)
o=b16.ids(sc)
sys.path.insert(0,str(R541/'Tools'))
import roll541
roll541.apply(sc,o);bpy.context.view_layer.update();sc.frame_set(171);bpy.context.view_layer.update()
import cloth541roll
cloth541roll.apply(sc,o);bpy.context.view_layer.update()
m=o['0937'].data.materials[0]
print('roll',m['KS541_atlas'],m['chart_count'],m['reference_ppm'],m.node_tree.nodes['物理密度 · 64 根纱线'].inputs['Scale'].default_value,flush=True)
for frame in (171,37,150,130,160,165,0,45,82,24,26):
 sc.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
 me=o['0937'].evaluated_get(dg).data;me.calc_loop_triangles()
 f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',f.ravel())
 a=np.empty((len(me.loops),2),'f');me.uv_layers['KS_Textile541'].data.foreach_get('uv',a.ravel());pts=a[f].astype('d')
 assert np.array_equal(a,np.load(R541/'Temp/clothUV_R0937.npz')['uv'])
 print(frame,len(f),np.min(.5*np.linalg.det(pts[:,1:]-pts[:,0:1])),flush=True)

