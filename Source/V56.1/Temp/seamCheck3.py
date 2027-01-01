from pathlib import Path
p=Path(__file__).resolve().parent
exec((p/'seamCapture.py').read_text('utf8').split('sample=')[0].replace('V56/Blender','V56.1/Temp').replace("'*.blend'","'*T2.blend'").replace("if len(args)>1","if False"))
for k in keys[:3]:
 o=obj[k]
 for m in list(o.modifiers):
  if m.name.startswith('R1 · 袖窿'):o.modifiers.remove(m)
exec((p.parent/'Tools/seam.py').read_text('utf8')); install_seam(s)
if len(args)>1:
 exec((p.parent/'Tools/overlap.py').read_text('utf8'));install_overlap(s)
frames=[354,880,958,1099,1159,1298]+list(range(1160,1316,9))+list(range(1619,1732,15))+list(range(1732,1747))+list(range(1747,1870,8))+list(range(1870,1890))+list(range(1891,2151,10))+list(range(2138,2151))
data={}
for f in frames:
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 v={};t={};trees={}
 for k in keys:
  m=obj[k].evaluated_get(dg).data
  x=v[k]=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel())
  if f==354:
   tri=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel());data[k+'t']=tri
   if k in ['0940','Dress']:data[k+'r']=np.array([i.vector for i in m.attributes['P1_garment'].data])
  tri=t[k]=data[k+'t']
  trees[k]=BV.FromPolygons(x.tolist(),tri.tolist(),all_triangles=True)
  data[k+str(f)]=x
 if f%3==0:print('height',f,np.round((v['0940'][171]-v['0940'][170])*1e3,2))
 for k,l in [('0940','0943'),('0940','Dress'),('0940','0972'),('0940','0938'),('0940','0939')]:
  h=trees[k].overlap(trees[l])
  if not h:continue
  i,j=np.array(h).T;u,w=t[k][i],t[l][j]
  if l=='0943':
   m=np.linalg.norm(v[k][u][:,:,None]-v[l][w][:,None],axis=-1).min((1,2))>1e-6;u,w=u[m],w[m]
  if len(u)>0:
   print(f,k,l,len(u),np.unique(u)[:32],np.unique(w)[:32])
   print('mapped',np.round(data[k+'r'][u].mean((0,1))*1000,2),'posed',np.round(v[k][u].mean((0,1))*1000,2))
   for trykey,K,U in [(k,l,u),(l,k,w)]:
    points=v[trykey][np.unique(U)];norms=[trees[K].find_nearest(x)for x in points]
    print('n',np.round(np.mean([np.array(j[1]) for j in norms],0),2),'dist',np.round(np.array([np.dot(np.array(y)-x,n)*1000 for x,(y,n,_,_) in zip(points,norms)]),2)[:12])
np.savez(p/'seamComp.npz',**data)

