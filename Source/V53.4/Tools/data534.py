from shell import *
import os,base64
os.environ['OMP_NUM_THREADS']='3'
import open3d as o
d=np.load(ROOT/'Temp/result.npz');p=d['p'];f=d['f'];tag=d['tag']
def b64(arr):return base64.b64encode(arr.tobytes()).decode('ascii')
def light(f):
 a,b,c=p[f].transpose(1,0,2);n=unit(np.cross(b-a,c-a))
 v=np.zeros_like(p)
 for j,(x,y,z) in enumerate([(a,b,c),(b,c,a),(c,a,b)]):
  angle=np.arccos(np.clip((unit(y-x)*unit(z-x)).sum(1),-1.,1.))
  np.add.at(v,f[:,j],n*angle[:,None])
 v=unit(v)
 # Short hemisphere rays for ambient shading in the viewer; no texture or coordinate change.
 scene=o.t.geometry.RaycastingScene(nthreads=3);scene.add_triangles(p.astype('f'),f.astype('uint32'))
 ids=np.unique(f);ao=np.ones(len(p))
 k=np.arange(160);z=(k+.5)*2/len(k)-1.;r=np.sqrt(1-z*z);ang=k*2.399963
 directions=np.c_[r*np.sin(ang),r*np.cos(ang),z]
 for i in range(0,len(ids),3000):
  ix=ids[i:i+3000];cos=v[ix]@directions.T;ls,ds=np.where(cos>.01)
  ray=np.c_[p[ix[ls]]+.085*v[ix[ls]],directions[ds]].astype('f')
  hit=scene.cast_rays(ray,nthreads=3)['t_hit'].numpy()
  w=cos[ls,ds];ao[ix]=1.-.56*np.bincount(ls,w*np.exp(-hit/55.),minlength=len(ix))/np.maximum(1,np.bincount(ls,w,minlength=len(ix)))
 return b64(np.c_[v,ao].astype('f'))
out=dict(p=b64(p.astype('f')),f=b64(f.astype('<u2')),n0=light(f[tag==0]),n1=light(f),before=int((tag==0).sum()))
(ROOT/'Temp/viewdata.json').write_text(json.dumps(out))
print('ready',len(p),len(f))
