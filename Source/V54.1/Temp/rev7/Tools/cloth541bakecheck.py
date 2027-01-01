from pathlib import Path
import sys,numpy as np,json
R541=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R541/'Tools'),str(R541.parent/'V53.16/Bridge'),str(R541.parent/'V53.16/Tools')]
if 'bpy' in sys.modules:
 import bpy,b16,cloth541bake
 path=next((R541/'Blender').glob('*.blend'),R541/'Temp/clothsaved.blend') if 'final' in sys.argv else R541/'Temp/clothsaved.blend'
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 sc=next(s for s in bpy.data.scenes if s.get('trial')==('B1'if 'final'in sys.argv else'A1'))
 b16.activate(sc,171);o=b16.ids(sc)
 if 'final'not in sys.argv:cloth541bake.apply(sc,o)
 dg=bpy.context.evaluated_depsgraph_get()
 items=[];extra={}
 for obj in sc.objects:
  if obj.type!='MESH' or obj.hide_render:continue
  me=obj.evaluated_get(dg).data
  if not len(me.polygons):continue
  me.calc_loop_triangles()
  f=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',f.ravel())
  def coords(key):
   a=np.empty((len(me.loops),2),'f');me.uv_layers[key].data.foreach_get('uv',a.ravel());return a[f].astype('d')
  items.append(coords('KS_Bake16'))
  if obj==o['Dress']:extra['Dress_KS_Textile54']=coords('KS_Textile54')
  if 'KS_Textile541' in me.uv_layers:extra['New_'+obj.get('id524',obj.name)]=coords('KS_Textile541')
  if obj==o['0943'] and 'KS_Textile541' in me.uv_layers:
   ext=f.min(axis=1)>=431
   for lay in ('衔接带','KS_Textile541','KS_Bake16'):
    extra['NeckJoin_0943_'+lay]=coords(lay)[ext]
  if obj.get('id524') in ('0941','0942') and me.materials[0].get('KS541_atlas','').startswith('CF'):
   ext=f.min(axis=1)>=(958 if obj.get('id524')=='0941' else 956)
   for lay in ('PMX_UV','KS_Textile541','KS_Bake16'):
    extra['Return_'+obj.get('id524')+'_'+lay]=coords(lay)[ext]
 print('meshes',len(items))
 np.savez(R541/'Temp/clothbakeCheck.npz',all_KS_Bake16=np.vstack(items),**extra)
else:
 from over16 import pairs
 stats={}
 for k,v in np.load(R541/'Temp/clothbakeCheck.npz').items():
  a,b=v[:,1]-v[:,0],v[:,2]-v[:,0]
  z=.5*(a[:,0]*b[:,1]-a[:,1]*b[:,0]);bad=z<5e-12
  nv=int((v<0).sum()+(v>1).sum());count=pairs(v).shape[1]
  print(k,len(v),z.min(),sum(bad),nv,count)
  stats[k]=dict(triangles=len(v),min_area=z.min(),nonpositive=int(sum(bad)),out_of_bounds=nv,overlap=count)
 (R541/'Audit/cloth541atlas.json').write_text(json.dumps(stats,indent=1),'utf8')
