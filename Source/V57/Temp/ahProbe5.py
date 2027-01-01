import bpy,numpy as np, json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree as BV
from collections import Counter
out=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(next(Path('V57/Temp').glob('*-T5.blend')).resolve()),load_ui=False,use_scripts=False)
s=next(scene for scene in bpy.data.scenes if scene.get('trial')=='B1');bpy.context.window.scene=s
keys=['0938','0939','0940','0943','0937','0972','Dress']
obj={k:next(o for o in s.objects if o.name.startswith('B1 / Dress' if k=='Dress' else 'K2 / '+k+'.') and not o.hide_render)for k in keys}
args=sys.argv[sys.argv.index('--')+1:]
s.frame_set(354);bpy.context.view_layer.update()
if 'bodice' in args:
 exec((out.parent/'Tools/bodice.py').read_text('utf8'));install_bodice(s)
if 'install' in args:
 for k in keys[:3]:
  o=obj[k]
  for m in list(o.modifiers):
   if m.name.startswith('S1 · 袖山前伸余量'):o.modifiers.remove(m)
 bpy.context.view_layer.update()
 exec((out.parent/'Tools/armhole.py').read_text('utf8'));print(install_armhole(s))
frames=[354]+[int(a)for a in args if a.isdigit()]
if 'bulk'in args:
 frames=[354]+list(range(0,195,2))+[359,400,444,540,572,760,863,900,1158,1166,1200,1220,1250,1280,1311,1412,1470,1522,1605,1619,1688,1738,1772,1806,1881,1920,2003,2013,2045,2155,2288,2318]
if 'full' in args:
 frames=[354]+list(range(2609,2770))+[24,36,42,86,124,126,128,130,132,135,140,144,146,150,154,156,1399,1738,1772,1806]
if 'post' in args:
 frames=[354]+list(range(1316,1427,4))+list(range(1619,1730,4))+list(range(1730,1891,6))+list(range(500,864,14))
tri={};data={};mask={};pins={};summary={}
for f in frames:
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 v={};trees={}
 for k in keys:
  ob=obj[k].evaluated_get(dg);m=ob.data
  x=v[k]=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel())
  if f==354:
   a=tri[k]=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',a.ravel());data[k+'t']=a
   if k=='0943':print('attributes',[(a.name,a.domain,a.data_type)for a in m.attributes])
  trees[k]=BV.FromPolygons(x.tolist(),tri[k].tolist(),all_triangles=True)
  if not 'full' in args:data[k+str(f)]=x
 for k in keys[:3]:
  if f==354:
   v0=v['0943'];dist=np.linalg.norm(v[k][:,None]-v0[None],axis=2);ii,jj=np.where(dist<1.e-6)
   pins[k]=(ii,jj);print('pins',k,len(ii), len(set(jj.tolist())))
   data[k+'i']=ii;data[k+'j']=jj
  ii,jj=pins[k]
  d=np.linalg.norm(v[k][ii]-v['0943'][jj],axis=1)
  if d.max()>1e-6:
   ix=d>1e-6;print('free',f,k,ii[ix],jj[ix],np.round(1e3*d[ix],2))
 stat={}
 for k,l in [('0938','0943'),('0939','0943'),('0940','0943'),('0940','0938'),('0940','0939'),('0938','0939'),('0938','0972'),('0939','0972'),('0940','0972'),('0940','Dress'),('0938','0937'),('0939','0937')]:
  h=trees[k].overlap(trees[l])
  if not h:continue
  i,j=np.array(h).T;u,w=tri[k][i],tri[l][j]
  if l=='0943':
   i=np.linalg.norm(v[k][u][:,:,None]-v[l][w][:,None],axis=-1).min((1,2))>1e-6;u,w=u[i],w[i]
  if len(u):
   stat[k+'/'+l]=len(u)
   print('contact',f,k,l,len(u),np.unique(u),np.unique(w))
   if not 'full'in args: print('mean', np.round(1e3*data[k+'354'][u].mean((0,1)),1), np.round(1e3*v[k][u].mean((0,1)),1))
 if stat:summary[f]=stat
 if f%20==0: print('frame',f,flush=True)
if not 'full'in args: np.savez(out/('ah'+args[0]+'.npz'),**data)
(out.parent/'Audit'/('ah'+args[0]+'.json')).write_text(json.dumps(summary,indent=1))
