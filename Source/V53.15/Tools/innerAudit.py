"""Read-only body garment edge inspection in Blender 5.3."""
import sys,bpy,json,numpy as np
from pathlib import Path
R15=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R15/'Tools'),str(R15.parent/'V53.14/Tools')]
from b14 import *
from inner15 import apply
def L(q):return np.linalg.norm(q,axis=-1)
def qstats(a):
 return np.round(np.percentile(a,[0,50,95,99,100]),6).tolist()
def angle(a,b):
 return np.rad2deg(np.arccos(np.clip((a*b).sum(-1)/np.maximum(1.e-15,L(a)*L(b)),-1,1)))
def arrays(data,key,n,ty='f'):
 a=np.empty((len(data),n),ty);data.foreach_get(key,a.ravel());return a
def compute(sc,dr,which):
 activate(sc,171)
 me=dr.evaluated_get(C.evaluated_depsgraph_get()).data
 v=arrays(me.vertices,'co',3).astype('d')*1000
 f=arrays(me.polygons,'vertices',3,'i')
 uv=arrays(me.uv_layers['Cut'].data,'uv',2)
 x,y,z=v.T;E=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);Es=np.sort(E,1)
 edges,ix,rev,n=np.unique(Es,axis=0,return_index=True,return_inverse=True,return_counts=True)
 rev=rev.ravel();ii=np.argsort(rev);ii0=np.r_[0,np.cumsum(n)[:-1]]
 bd=E[ix[n==1]]
 arm=bd[(z[bd].min(1)>1200)&(z[bd].max(1)<1419)]
 nxt=dict(arm.tolist());middle=arm[:,1];front=arm[:,0];back=np.array([nxt[i]for i in middle])
 vt=angle(v[middle]-v[front],v[back]-v[middle])
 ie=edges[n==2];is1=ii[ii0[n==2]]%len(f);is2=ii[ii0[n==2]+1]%len(f)
 cn=arrays(me.corner_normals,'vector',3).astype('d')
 pn=arrays(me.polygons,'normal',3).astype('d')
 vn=arrays(me.vertices,'normal',3).astype('d')
 da=angle(pn[is1],pn[is2]);dn=angle(vn[ie[:,0]],vn[ie[:,1]])
 nsplit=angle(vn[f.ravel()],cn)
 pts=v[ie].mean(1)
 mpt=v[f].mean(1)
 xs,ys,zs=pts.T
 regions={'posterior':(abs(xs)<10)&(ys>0)&(zs>1165),
          'waist':(zs>=1100)&(zs<=1166),
          'upper':(zs>=1165),
          'armLo':(abs(xs)>60)&(zs>=1243)&(zs<1330)}
 out={'vertex_count':len(v),'face_count':len(f),'border_count':len(bd),'arm_edges':len(arm),'turn':qstats(vt),'kinks_over_25':int((vt>25).sum()),'non_manifold_3plus':int((n>2).sum()),'cut_false':int(np.sum((uv[:,1]>.55)&(uv[:,0]<.00145))),'custom_normals':me.has_custom_normals,'regions':{}}
 ctw=(z[bd].min(1)>1165)&(abs(x[bd]).max(1)<10)&(y[bd].min(1)>0)&(z[bd].max(1)<1419)
 out['posterior_axis_unjoined_edges']=int(ctw.sum())
 for name,m in regions.items():
  ff=np.unique(np.r_[is1[m],is2[m]])
  split=nsplit.reshape(-1,3)[ff].ravel()
  out['regions'][name]={'edges':int(m.sum()),'face_dihedral':qstats(da[m]),'vertex_normal_delta':qstats(dn[m]),'corner_to_vertex':qstats(split),'split_over_0_1':int((split>.1).sum()),'invalid_vertices':int((~np.isfinite(vn[ie[m]])).sum())}
 print(which,out['turn'],out['cut_false'],out['regions']['posterior'],flush=True)
 pose=[]
 for k in (171,37,130,150,160,165):
  activate(sc,k)
  ob=dr.evaluated_get(C.evaluated_depsgraph_get()).data
  co=arrays(ob.vertices,'co',3).astype('d')*1000
  a=angle(co[middle]-co[front],co[back]-co[middle])
  pose.append(co);out['turn'+str(k)]=qstats(a)
  out['kinks'+str(k)]=int((a>25).sum())
 return out,np.stack(pose),arm
out={'order':['min','p50','p95','p99','max'],'unit':'angles in degrees. Distances in mm. Armhole turns are unsigned 3D changes in direction at a trim vertex.', 'mode':'disk'if 'disk'in sys.argv else 'replay'}
for tag in ('B1','C1'):
 if 'disk'in sys.argv:
  bpy.ops.wm.open_mainfile(filepath=str(next((R15/'Blender').glob('*.blend'))),load_ui=False)
  sc=next(sc for sc in B.scenes if sc.get('trial')==tag);activate(sc,171);oo=ids(sc)
 else:
  sc,oo,_=get14('B1');activate(sc,171)
  if tag=='C1':apply(sc,oo)
 out[tag],p,arms=compute(sc,oo['Dress'],tag)
 if tag=='B1':base=p
sel=np.zeros(len(p[0]),bool);sel[arms]=True
dv=L(p-base)
out['delta171']=qstats(dv[0,sel])
out['elsewhere_peak']=float(dv[:,~sel].max())
out['trim_peak']=float(dv[:,sel].max())
print(out['delta171'],out['elsewhere_peak'],out['trim_peak'])
(R15/'Audit/inner15.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')

