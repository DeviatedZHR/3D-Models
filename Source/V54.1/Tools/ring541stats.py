from ring541math import *
from ring541opt import scene
from scipy.spatial import ConvexHull
def values(A):
 return np.percentile(A,[0,5,50,95,100]).round(6).tolist()
def uvec(n):
 x=unit(np.cross([0.,1.,0.],n));y=np.cross(n,x);return np.stack([x,y],1)
def centroid(P):
 z=P[ConvexHull(P).vertices];v=np.roll(z,-1,axis=0)
 a=z[:,0]*v[:,1]-z[:,1]*v[:,0]
 return ((z+v)*a[:,None]).sum(0)/(3*a.sum())
def measure(R,body,sgn):
 c=R.mean(0);n=np.linalg.svd(R[112:368]-np.mean(R[112:368],0),full_matrices=False)[2][2];n*=np.sign(n[2])
 E=uvec(n)
 def cross(h):
  sec=section(body,c+n*h,n);loc=(sec-c)@E
  return centroid(loc),np.ptp(loc,axis=0)
 ctr,ds=cross(0);ra=R[rf]
 ray=np.vstack([R,ra.mean(1),((ra+np.roll(ra,1,axis=1))*.5).reshape(-1,3)])
 from ring541opt import sdf
 gap=sdf(sgn,ray)
 co=R[:112]-c;ang=np.degrees(np.arctan2(length(cross(3)[0]-cross(-3)[0]),6.))
 return [*c,*n,*ctr,*ds,float(ang),*np.ptp(co@E,axis=0),float(np.ptp(co@n)),*values(gap),int(np.sum(gap<0))]
tag=sys.argv[-1] if len(sys.argv)>1 else 'trial'
trial=np.load(T/f'ring541{tag}.npz');new=trial['p'];Q=(new-Z0[:,None,:])@rot+R0
assert np.array_equal(trial['f'],rf)
rows=trial['rows'];out={'sha256':str(trial['sha']),'role':tag,'frames':172,'notes':'Motion in original ring bone coordinates, rest F171 mm. Finger center = area centroid of the convex polygon of the middle finger cross section at the band center. Tangent from ±3 mm sections. Signed distance from ring vertices, triangle centers and edge midpoints to the hand surface. Intersections from Blender triangle BVH. Metal-to-enamel design contacts are not counted.','col':['cx','cy','cz','ax','ay','az','dx','dy','finger_x','finger_y','axis_error_deg','ring_x','ring_y','bandwidth','skin_min','skin_p05','skin_median','skin_p95','skin_max','inside_samples'],'before':[],'after':[]}
for i in range(172):
 scenei=scene(V[i]);out['before'].append(measure(r,V[i],scenei));out['after'].append(measure(Q[i],V[i],scenei))
for k,j in [('before',1),('after',2)]:
 z=np.array(out[k]);xyz=z[:,:3];q=z[:,6:8];off=length(q)
 info={'bvh_max':int(rows[:,j].max()),'bvh_min':int(rows[:,j].min()),'bvh_frames':int(np.count_nonzero(rows[:,j])),'center_offset_mm':values(off),'section_drift_mm':values(length(q-q[171])),'axis_error_deg':values(z[:,10]),'sampled_nearest_mm':values(z[:,14]),'f171':z[171].round(5).tolist(),'rigid_drift_mm':float(length(xyz-xyz[171]).max())}
 out[k+'_stats']=info;print(k,info,flush=True)
if (T/f'ring541clearance{tag}.npz').exists():
 rawc=np.load(T/f'ring541clearance{tag}.npz')
 if np.array_equal(rawc['sha'],trial['sha']):
  clear=rawc['data']
  out['clearance_methods']=['0845/0846/0847 vertex to hand mesh surface','hand vertex to 0845/0846/0847 mesh surface','interior edge-edge','min of 3, valid only for non-intersecting meshes']
  out['after_stats']['geometric_clearance_mm']=values(clear[:,-1])
  out['after_stats']['geometric_clearance_min_frame']=int(clear[:,-1].argmin())
  out['geometric_clearance_mm']=clear.tolist()
(T/f'ring541{tag}.json').write_text(json.dumps(out,indent=1))
