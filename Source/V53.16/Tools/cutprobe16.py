"""V53.16: cross-checked nearest points, normals and fixed-panel probe.
Run alongside cutmesh16.py, e.g. python -B Tools/cutprobe16.py C1 D1.
Coordinates are in mm throughout, except cm^2 panel area and dimensionless strain.
"""
from cutmesh16 import *
import open3d as o3

def edges(t):
 e,c=np.unique(np.sort(t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0,return_counts=True)
 return e[c==1]

def surface(p,t,pts):
 sc=o3.t.geometry.RaycastingScene(nthreads=1)
 sc.add_triangles(np.ascontiguousarray(p,'f'),np.ascontiguousarray(t,'u4'))
 nearest=sc.compute_closest_points(np.ascontiguousarray(pts,'f'),nthreads=1)
 tri=nearest['primitive_ids'].numpy()
 bary=nearest['primitive_uvs'].numpy()
 hit=nearest['points'].numpy()
 n=nearest['primitive_normals'].numpy()
 d=pts-hit
 dist=np.linalg.norm(d,axis=1)
 proj=np.einsum('ij,ij->i',d,n)
 signed=np.where(proj>=0,dist,-dist)
 # Distance to the actual open edge segment, not merely the owner triangle or vertex.
 e=edges(t)
 assert len(e)
 a,b=p[e].astype(float).transpose(1,0,2)
 uv=b-a;sl=(uv*uv).sum(1)
 rimdist=np.full(len(hit),1e5)
 active=np.flatnonzero(np.minimum(bary.min(1),1-bary.sum(1))<.01)
 for sub in np.array_split(active,1+len(active)//220):
  w=hit[sub,None,:]-a
  s=np.einsum('ijk,jk->ij',w,uv)/np.maximum(sl,1e-12)
  r=w-np.clip(s,0,1)[:,:,None]*uv
  rimdist[sub]=np.sqrt(np.einsum('ijk,ijk->ij',r,r).min(1))
 return signed,proj,hit,n,tri,rimdist<.005

def edgeratio(p,q,t):
 s=np.roll(t,-1,axis=1)
 base=np.linalg.norm(p[t]-p[s],axis=-1)
 now=np.linalg.norm(q[t]-q[s],axis=-1)
 ratio=np.where(base>1,now/np.maximum(base,1e-7),0)
 return ratio

def probe(tag,m):
 v,ft=m['coat'];u,g=m['dress']
 tt=frame(ft,171)
 pack={};cache=[]
 for j in [171,37,130,150,160,165]:
  f=frame(ft,j);pt,n,w=tridata(v[j],f)
  base,n0,w0=tridata(v[171],f)
  signed,proj,hit,wn,idw,rim=surface(u[j],frame(g,j),pt)
  area=stat_points(base)
  angle=np.rad2deg(np.arccos(np.clip(abs(np.einsum('ij,ij->i',n,wn)),0,1)))
  rows={}
  for k0 in ('front','main','side','belly','back'):
   mask=area[k0]&(w>1e-4)
   z=mask&(signed<0)
   stat={'faces':int(mask.sum()),'size_cm2':w[mask].sum()/100,'negative':int(z.sum()),'negative_rim':int((z&rim).sum()),'rim':int((mask&rim).sum()),'negative_area_pct':float(w[z].sum()/w[mask].sum()*100)}
   for name,h in [('signed',signed),('dot',proj),('abs',abs(signed)),('angle',angle)]:
    d=h[mask];q=qtl(d,w[mask])
    stat[name]=np.round([d.min(),*q,d.max()],5).tolist()
   rows[k0]=stat
  pack[str(j)]=rows
  if j in [171,37]:print(tag,j,rows['front']['signed'],'lateral rim / neg',rows['side']['negative_rim'],rows['side']['negative'],flush=True)
  if j not in (171,37):continue
  for i in np.flatnonzero((area['front']|area['side']|area['belly'])&(w>1e-4)):
   group='前片' if area['front'][i]else'腹前' if area['belly'][i]else'侧腰至腋下'
   cache.append([tag,j,group,i,*f[i],*np.round([*pt[i],*hit[i],signed[i],proj[i],angle[i],w[i]],5),int(idw[i]),int(rim[i])])
 with (U/('cuts16signed'+tag+'.csv')).open('w',encoding='utf-8-sig',newline='')as h:
  writer=csv.writer(h);writer.writerow(['版本','帧','原分区','三角面序号','顶点0','顶点1','顶点2','面心X','面心Y','面心Z','白搭最近X','白搭最近Y','白搭最近Z','符号间距_mm','白搭面法线投影_mm','两面夹角_deg','外衣面积_mm2','最近面序号','衣缘0.005mm内'])
  writer.writerows(cache)
 meta={'tag':tag,'stats':pack,'column_order':['min','p50','p90','p95','max'],'method':'Closest point on white fabric Q to blue face centroid P. signed = sign((P-Q) dot normalQ) * ||P-Q||, sign(0)=1; dot = projection, angle = acute angle between geometric normals. Current area weights, F171 per-version region. Open boundary if nearest segment <=0.005 mm. Normals at open rims may point behind an out-of-panel point; a negative alone does not establish a collision.'}
 (U/('cuts16signed'+tag+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf-8')
 return meta

def stable(m0,m1):
 common=None
 for m in (m0,m1):
  for j in [171,37]:
   t=frame(m['coat'][1],j)
   index=set(map(tuple,np.sort(t,axis=1)))
   common=index if common is None else common&index
 p0,ft=m0['coat'];f=frame(ft,171);center,norm,w=tridata(p0[171],f)
 assert p0.shape==m1['coat'][0].shape
 allowed=np.array([tr in common for tr in map(tuple,np.sort(f,axis=1))])&(w>1e-4)
 zones=stat_points(center)
 zones['innerFront']=zones['front']&(abs(center[:,0])<80)
 zones['armFront']=zones['front']&(abs(center[:,0])>=80)
 table={}
 for k0 in ['front','innerFront','armFront','belly','side','back']:
  sel=zones[k0]&allowed
  t=f[sel];base=w[sel]
  stat=dict(triangles=len(t),panel_cm2=round(base.sum()/100,4),kept_pct=round(100*base.sum()/w[zones[k0]].sum(),5))
  for tag,m in [('C1',m0),('D1',m1)]:
   p=m['coat'][0];gar,face=m['dress']
   d={}
   for j in [171,37]:
    v,n,h=tridata(p[j],t)
    signed,projected,_,tarn,_,rim=surface(gar[j],frame(face,j),v)
    angle=np.rad2deg(np.arccos(np.clip(abs(np.einsum('ij,ij->i',n,tarn)),0,1)))
    d[str(j)]={'signed':qtl(signed,base).round(5).tolist(),'dot':qtl(projected,base).round(5).tolist(),'angle':qtl(angle,base).round(5).tolist(),'rim':int(rim.sum()),'negative':int((signed<0).sum()),'negative_rim':int(((signed<0)&rim).sum()),'over10':round(100*base[signed>10].sum()/base.sum(),4)}
   e=np.unique(np.sort(t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0)
   minimum=np.minimum(*[np.linalg.norm(s['coat'][0][171,e[:,0]]-s['coat'][0][171,e[:,1]],axis=1)for s in (m0,m1)])
   e=e[minimum>1]
   le=np.linalg.norm(p[[171,37]][:,e[:,0]]-p[[171,37]][:,e[:,1]],axis=2)
   stretch=le[1]/le[0]
   ratio=np.minimum(*[np.linalg.norm(s['coat'][0][171,t]-s['coat'][0][171,np.roll(t,-1,1)],axis=2)for s in(m0,m1)])
   overs=((edgeratio(p[171],p[37],t)>1.2)&(ratio>1)).any(1)
   d['edges']=len(e);d['p95']=float(np.percentile(stretch,95));d['peak']=float(stretch.max());d['over20']=100*base[overs].sum()/base.sum()
   stat[tag]=d
  table[k0]=stat
 out={'source':'C1 F171 panel IDs shared by C1,D1 in frames 171,37. All weighted statistics keep C1 F171 triangle areas. Edges are unique and longer than 1 mm in both neutral shapes. Stretch relative to each version F171. Dot and signed refer to nearest point on white fabric.','quantiles':[.5,.9,.95],'rows':table}
 (U/'cuts16matched.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
 print('Stable',table['front'])
 return out
if __name__=='__main__':
 for tag in ['C1','D1']:
  if tag in sys.argv:probe(tag,data(tag))
 if 'D1'in sys.argv:stable(data('C1'),data('D1'))
 if 'dryrun'in sys.argv:
  v=data('C1');stable(v,v)

