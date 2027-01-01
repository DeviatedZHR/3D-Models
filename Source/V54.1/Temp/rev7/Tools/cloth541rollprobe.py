from pathlib import Path
import numpy as np,sys,bpy
R541=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R541.parent/'V53.16/Tools'))
import b16
bpy.ops.wm.open_mainfile(filepath=str(next((R541/'Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='B1');b16.activate(sc,171)
o=b16.ids(sc)
sys.path.insert(0,str(R541/'Tools'))
import roll541,hashlib
fingerprint=lambda:hashlib.sha256((R541/'Tools/roll541.npz').read_bytes()).hexdigest()
source_id=fingerprint();print(source_id,flush=True)
roll541.apply(sc,o);bpy.context.view_layer.update();sc.frame_set(171);bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
for key,ob in o.items():
 if key!='0937' or ob.hide_render or ob.type!='MESH':continue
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
 assert fingerprint()==source_id
 np.savez(R541/'Temp'/f'cloth_R{key}.npz',roll=source_id,p=p,li=li,idx=tri,uv=a,polys=polys,uv0=uv0)
