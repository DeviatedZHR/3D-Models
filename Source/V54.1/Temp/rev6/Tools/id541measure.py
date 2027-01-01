from id541 import *
import open3d as od
from scipy.spatial import cKDTree
band=[(266,227),(283,203),(305,220),(322,247),(339,275),(340,310),(325,350),(311,393),(305,407),(291,380),(258,325),(248,301),(254,268)]
def nearest(pts):
 t=od.t.geometry.RaycastingScene(nthreads=3)
 t.add_triangles(od.core.Tensor.from_numpy(p.astype('f')),od.core.Tensor.from_numpy(f[labels==4].astype('uint32')))
 r=t.compute_closest_points(od.core.Tensor.from_numpy(pts.astype('f')),nthreads=3)
 body=r['points'].numpy();return np.linalg.norm(body-pts,axis=1),body
def interval(d):return np.round(np.percentile(d,[0,5,50,95,100]),3).tolist()
def counts(a):return {main[i]:int(np.count_nonzero(a==i))for i in np.unique(a)}
def one(tag):
 q=np.load(T/f'id541{tag}.npz');vis=q['visible'];m=q['matrix'];z=q['z'];fi=q['faces'];im=Image.new('L',(1000,734),0);ImageDraw.Draw(im).polygon(band,fill=255)
 mask=np.asarray(im)>0
 out={'pixel_polygon':band,'visible':counts(vis[mask]),'after_removing_0937':counts(shown(np.concatenate([z[:1]*0-1e10,z[1:]]))[mask])}
 y,x=np.nonzero(mask);idx=fi[vis[y,x],y,x];xyz=np.stack([(x+.5-500)*.443,(y+.5-367)*.443,z[vis[y,x],y,x]],1)@m+q['ctr']
 a,b,c=p[f[idx]].transpose(1,0,2);n=np.cross(b-a,c-a);n/=np.linalg.norm(n,axis=1)[:,None]
 dist,pts=nearest(xyz);out['mm_to_nearest_0972']=interval(dist);out['camera_dir_dot_triangle_normal']=interval(n@m[2])
 tris=f[labels==0];first=tris.min();ii,ns=np.unique(idx[vis[y,x]==0],return_counts=True)
 vertices=np.unique(f[ii]);dv,bv=nearest(p[vertices]);rim=np.load(R/'Tools/collar541.npz')['rim']
 out['triangles']={int(j-np.flatnonzero(labels==0)[0]):[int(cnt),(f[j]-first).tolist()]for j,cnt in zip(ii,ns)}
 out['vertices']={int(j-first):[int((j-first) in rim),round(float(g),2),p[j].round(2).tolist(),u.round(2).tolist()]for j,g,u in zip(vertices,dv,bv)}
 out['range_xyz_mm']=[xyz.min(0).round(2).tolist(),xyz.max(0).round(2).tolist()]
 print(tag, json.dumps(out,ensure_ascii=False),flush=True)
 yy,xx=np.nonzero(vis==0);pall=np.stack([(xx+.5-500)*.443,(yy+.5-367)*.443,z[0,yy,xx]],1)@m+q['ctr'];D=np.zeros(vis.shape,'f');D[yy,xx]=nearest(pall)[0]
 np.save(T/f'id541{tag}_gap.npy',D)
 return out
answer={'sha256':str(G['sha']),'unit':'mm','percentiles':[0,5,50,95,100],'vertex_fields':['is_anchor','distance_mm','point_xyz','closest_skin_xyz'],'triangle_fields':['pixels','vertices'],'method':'F171 orthographic. Two-sided visible evaluated mesh IDs, full render meshes except stool. Traced dark interior polygon in 39/40 opening render repeated unchanged at 38/40. No object material alpha or anti-aliasing. Euclidean shortest distance from visible 0937 points to 0972 triangulated surface, NOT camera depth. Triangle and vertex indices zero-based evaluated 0937 order.','opening':one('opening'),'ref':one('ref')}
(T/'id541findings.json').write_text(json.dumps(answer,indent=1))
