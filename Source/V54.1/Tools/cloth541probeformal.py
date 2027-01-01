from pathlib import Path
import numpy as np,sys,bpy
R541=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R541.parent/'V53.16/Tools'))
import b16
bpy.ops.wm.open_mainfile(filepath=str(next((R541/'Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='B1');b16.activate(sc,171)
o=b16.ids(sc)
dg=bpy.context.evaluated_depsgraph_get()
for key,ob in o.items():
 if key not in 'Dress 0940 0938 0939 0935 0936 0941 0942 0937 0948 0949 0950'.split():continue
 if ob.hide_render or ob.type!='MESH':continue
 ev=ob.evaluated_get(dg);m=ev.data;src=ob.data
 p=np.array([(ev.matrix_world@v.co)[:] for v in m.vertices])*1000
 if not len(p):continue
 print(key,ob.name,len(src.loops),len(m.loops),[(x.name if x else '')for x in src.materials],p.min(0).astype(int),p.max(0).astype(int),flush=True)
 if len(m.loops)!=len(src.loops) or not len(src.loops):continue
 if 'KS_Bake16' not in m.uv_layers:continue
 a,b=[np.array([z.uv[:] for z in u.uv_layers['KS_Bake16'].data])for u in [m,src]]
 if abs(a-b).max()>1.e-7:continue
 m.calc_loop_triangles()
 polys=np.array([q.polygon_index for q in m.loop_triangles])
 tri=np.array([q.loops[:] for q in m.loop_triangles])
 li=np.array([q.vertex_index for q in m.loops])
 uv0=np.array([z.uv[:] for z in m.uv_layers.active.data])
 np.savez(R541/'Temp'/f'clothFormal_{key}.npz',static_fit=bool(src.materials[0].get("KS541_fitted",False)),chest_fit=bool(ob.get("KS541_chest_grain_static",False)),atlas_tag=src.materials[0].get('KS541_atlas',key),p=p,li=li,idx=tri,uv=a,polys=polys,uv0=uv0)
