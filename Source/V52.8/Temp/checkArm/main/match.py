exec((__import__('pathlib').Path(__file__).parent/'inspect_combo.py').read_text().split("a={}")[0])
from mathutils.geometry import barycentric_transform
d={}
for pose in 'RAU':
 sc=ss[pose+'R2'];o=piece(sc,'Metal');o.data=o.data.copy();forge.dress(o,3,3)
 d[pose]={name:(1000*v,tri) for name,(v,tri) in test.meshdata(sc).items()}
print('KEYS',list(d['R']),flush=True)
z={}
for fix,cloth in [('0958','0937'),('0000','0938'),('0954','0939'),('0958','0940')]:
 sel=fix+'-'+cloth;z[sel]={}
 for pose in 'RAU':
  p,f=d[pose][cloth];v=d[pose][fix][0]
  if pose=='R':
   b=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
   h=[b.find_nearest(x) for x in v]
   js=np.argsort([x[3] for x in h])[:30]
   near=[(ix,f[h[ix][2]],h[ix][0]) for ix in js]
  zz=[np.linalg.norm(np.asarray(barycentric_transform(x,*[Vector(a)for a in d['R'][cloth][0][tr]],*[Vector(a)for a in p[tr]]))-v[ix])for ix,tr,x in near]
  z[sel][pose]=[np.percentile(zz,[25,50,75]).round(2).tolist(),v.mean(0).round(2).tolist()]
for name in ('0972','Dress','0937','0940','0943','0974'):
 if name not in d['A']:continue
 p=d['A'][name][0]
 for area,mask in [('cen',(abs(p[:,0])<78)&(p[:,1]<-25)&(p[:,2]>1210)&(p[:,2]<1335)),('arm',(p[:,0]<-72)&(p[:,0]>-134)&(p[:,2]>1280)&(p[:,2]<1390))]:
  if mask.any():
   u=d['U'][name][0][mask]-d['R'][name][0][mask]
   z[area+name]=[len(u),np.percentile(np.linalg.norm(u,axis=1),[50,95]).round(2).tolist()]
dump(s/'track.json',z)
for pose in 'RU':
 sc=ss[pose+'R2'];C.window.scene=sc;sc.frame_set(1)
 for a,k in [(0,'f'),(-46,'s')]:
  local['film']=(a,0,0,0,1414,1026)
  camera(sc,'film')
  sc.cycles.samples=6;sc.render.resolution_x=744;sc.render.resolution_y=920
  sc.render.filepath=str(s/('K-'+pose+'-'+k+'.webp'));C.view_layer.update()
  bpy.ops.render.render(write_still=True,scene=sc.name)
