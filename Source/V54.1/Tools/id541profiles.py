from pathlib import Path
import json,sys,numpy as np
import id541 as z
import open3d as od
from PIL import Image,ImageDraw
T=z.T
G=np.load(T/'id541data.npz');a=[129,133,138,142,146,151,839];b=[132,137,141,145,149,833,837];c=[139,143,147,150,158,838,840]
inner=[133,138,142,146,151];middle=[137,141,145,149,833]
bands=[json.loads((T/'id541findings.json').read_text())['opening']['pixel_polygon'],[(399,264),(422,222),(451,183),(467,172),(485,206),(507,216),(520,159),(541,157),(557,205),(560,264),(544,316),(495,386),(457,441),(414,507),(423,430),(409,344)]]
def stats(arr):
 arr=np.asarray(arr)
 if not len(arr):return None
 return np.round(np.percentile(arr,[0,5,50,95,100]),4).tolist()
def listed(arr):
 return {z.main[j]:int(np.sum(arr==j))for j in np.unique(arr)}
def proc(tag):
 data=G if tag=='first' else np.load(T/f'id541data_{tag}.npz')
 p,f,keys,ids=[data[k]for k in ('p','f','keys','id')];labels=np.array([z.main.index(k) if k in z.main else z.main.index('Other')for k in keys])[ids]
 first=f[labels==0].min();fp0=np.flatnonzero(labels==0)[0];faces=f[labels==0]-first
 shell=p[first:first+faces.max()+1]
 skin=od.t.geometry.RaycastingScene(nthreads=3)
 skin.add_triangles(od.core.Tensor.from_numpy(p.astype('f')),od.core.Tensor.from_numpy(f[labels==4].astype('uint32')))
 def nearest(xyz):
  r=skin.compute_closest_points(od.core.Tensor.from_numpy(np.ascontiguousarray(xyz,'f')),nthreads=3)
  v=r['points'].numpy().astype(float);return np.linalg.norm(xyz-v,axis=1),v,r['primitive_normals'].numpy().astype(float)
 dd,bb,nn=nearest(shell)
 q={'sha':str(data['sha']),'variant':tag,'mode':'temporary modifier over prior readback'if tag.startswith('try')else 'readback',
  'indexing':'0937 evaluated vertex IDs, 0-based. F171, all xyz in mm. Unweighted visible pixel statistics. Distances Euclidean from 0937 points to nearest 0972 mesh, never ray thickness. Diagnostic distance bins only, no compliance test.',
  'stats':'min, p5, median, p95, max. Horizontal widths count visible classified points on each nonempty screen row at pixel centers. Hair and all other visible mesh occlusion retained. Chord lengths are geometric pre-occlusion.',
  'bands':dict(inner=a,adjacent=b,return_lip=c),'vertices':{j:dict(xyz=shell[j].round(3).tolist(),distance_mm=float(dd[j]),nearest_xyz=bb[j].round(3).tolist())for j in a+b+c},
  'strips':dict(central_inner_mm=stats(dd[inner]),central_adjacent_mm=stats(dd[middle]),central_return_lip_mm=stats(dd[c[1:-1]])),
  'chords_xyz_mm':[round(float(np.linalg.norm(shell[i]-shell[j])),3)for i,j in zip(inner,middle)],'views':{}}
 for k,key in enumerate(['opening','opening2']):
  g=np.load(T/f'id541{key}.npz')
  M=g['matrix'];center=g['ctr'];pitch=float(g['width']/1000)
  u=(p-center)@M.T;u[:,:2]=u[:,:2]/pitch+[499.5,366.5];dep,fi=z.draw(u,f,labels,1000,734);vis=z.shown(dep)
  qv=q['views'][key]={'az':int(g['az']),'el':int(g['el']),'pixel_mm':pitch,'source_polygon':bands[k]}
  im=Image.new('L',(1000,734));ImageDraw.Draw(im).polygon([tuple(pt)for pt in bands[k]],fill=255)
  mask=np.asarray(im)>0
  roi=mask&(vis==0)
  qv['fixed_roi_first_hit']=listed(vis[mask]);qv['fixed_roi_after_0937_removed']=listed(z.shown(np.concatenate([dep[:1]*0-1.e10,dep[1:]]))[mask])
  y,x=np.nonzero(vis==0);xyz=np.stack([(x-499.5)*pitch,(y-366.5)*pitch,dep[0,y,x]],1)@M+center
  dist,pts,normal=nearest(xyz);gap=np.zeros(vis.shape,float);gap[y,x]=dist
  tr=fi[0]-fp0
  m=(vis==0)&np.isin(tr,np.flatnonzero(np.isin(faces,a+b+c).all(1)))
  m1=(vis==0)&np.isin(tr,np.flatnonzero(np.isin(faces,a+b).all(1)))
  # Re-sample the very same barycentric material points lying under the pre-change screen polygon.
  initial=np.load(T/f'id541{key}.npz');iy,ix=np.nonzero(mask & (initial['visible']==0));it=initial['faces'][0,iy,ix]
  offset=np.flatnonzero(z.labels==0)[0];ur=(z.p[z.f[it]]-center)@M.T
  uv0=(np.stack([ix,iy],-1)-[499.5,366.5])*pitch;C0=ur[:,1,:2]-ur[:,0,:2];C1=ur[:,2,:2]-ur[:,0,:2];V0=uv0-ur[:,0,:2]
  area=C0[:,0]*C1[:,1]-C0[:,1]*C1[:,0]
  wb=(V0[:,0]*C1[:,1]-V0[:,1]*C1[:,0])/area;wc=(C0[:,0]*V0[:,1]-C0[:,1]*V0[:,0])/area
  tr0=z.f[it]-z.f[z.labels==0].min()
  # Lock original triangle triplets. Blender tessellation may rotate a diagonal after a coordinate update.
  rloc=np.einsum('nij,ni->nj',shell[tr0],np.stack([1-wb-wc,wb,wc],1))
  rd,rt,normalr=nearest(rloc)
  vdot=np.abs(normalr@M[2]);jj=int(np.argmin(vdot));ang=np.degrees(np.arcsin(np.clip(vdot,0,1)))
  qv['tracked_roi_material']=dict(count=len(ix),nearest_mm=stats(rd),near_5_count=int(np.sum(rd<=5)),far_10_count=int(np.sum(rd>10)),far_20_count=int(np.sum(rd>20)),near_5_mm=stats(rd[rd<=5]),far_5_mm=stats(rd[rd>5]),tangent_angle_deg=stats(ang),nearest_tangent_sample=dict(uv0=[int(ix[jj]),int(iy[jj])],xyz=rloc[jj].round(3).tolist(),nearest_skin_xyz=rt[jj].round(3).tolist(),mm=round(float(rd[jj]),3),angle=round(float(ang[jj]),3)),retessellated_samples=int(np.count_nonzero(np.any(np.sort(faces[it-offset],1)!=np.sort(tr0,1),1))))
  def profile(sel):
   yy,xx=np.nonzero(sel);rows=np.unique(yy);r=sel.sum(1);i=int(r.argmax());ids=np.flatnonzero(sel[i])
   qs=dict(count=int(sel.sum()),screen_area_mm2=round(float(sel.sum()*pitch**2),4),nearest_skin_mm=stats(gap[sel]),distance_le_3_count=int((gap[sel]<=3).sum()),distance_le_5_count=int((gap[sel]<=5).sum()),distance_gt_10_count=int((gap[sel]>10).sum()),distance_gt_20_count=int((gap[sel]>20).sum()),near_le_5_mm_distribution=stats(gap[sel&(gap<=5)]),far_gt_5_mm_distribution=stats(gap[sel&(gap>5)]),row_width_px=stats(r[rows]),row_width_mm=stats(r[rows]*pitch),row_count=len(rows))
   if len(ids):qs['widest_row_uv']=[int(ids[0]),i,int(ids[-1])]
   return qs
  qv['traced_roi_0937']=profile(roi);qv['inner_strip']=profile(m1);qv['through_return_lip']=profile(m)
  qv['proj_chords_px']=[];qv['inner_nearest_tangency']=[]
  for j,l in zip(inner,middle):
   s1=u[first+j,:2];s2=u[first+l,:2]
   qv['proj_chords_px'].append(dict(indices=[j,l],length_px=round(float(np.linalg.norm(s1-s2)),2),inner_uv=s1.round(1).tolist(),outer_uv=s2.round(1).tolist(),nearest_skin_normal_view_dot=round(float(nn[j]@M[2]),5)))
  # Camera tangency on the closest skin of the central lip, using visible surface samples.
  for sample in [inner,middle]:
   ss=np.asarray(sample);j=int(ss[np.argmin(np.abs(nn[ss]@M[2]))])
   qv['inner_nearest_tangency'].append(dict(vertex=j,gap_mm=float(dd[j]),skin_normal_view_dot=round(float(nn[j]@M[2]),6),uv=u[first+j,:2].round(1).tolist()))
  np.savez_compressed(T/f'id541profiles_{tag}_{key}.npz',sha=str(data['sha']),gap=gap.astype('f'),vis=vis.astype('u1'),mask=mask,strip=m,liplane=m1,vid=tr.astype('i'))
  print(tag,key,'fixed',qv['fixed_roi_first_hit'],'roi',qv['traced_roi_0937']['nearest_skin_mm'],'visible',qv['through_return_lip']['row_width_mm'],'dist',qv['through_return_lip']['nearest_skin_mm'],flush=True)
 (T/f'id541profiles_{tag}.json').write_text(json.dumps(q,indent=1))
 print(tag,q['strips'],q['chords_xyz_mm'],flush=True)
if __name__=='__main__':
 for tag in sys.argv[1:]:proc(tag)
