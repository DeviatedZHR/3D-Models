"""Review the chosen contact labels against the actual V49 source motion. No contact force assumed."""
from lab import *
sys.path.insert(0,str(V/'Motion'))
import retarget as rt
def radial(x,h,k):
 d=k-h;t=np.clip(dot(x-h,d)/dot(d,d),0.,1.)
 return norm(x-h-t[:,None]*d,axis=1)
def run():
 s=refs()
 rows=[];details=[]
 for c in ['seat','rise']:
  meta=json.loads((V/f'Motion/Controls/{c}.json').read_bytes())
  b=rt.Bvh(V/'Motion/sources'/meta['source'])
  assert b.sha==meta['sha256']
  xyz=rt.source(b,rt.mapping(b),*meta['inclusive'],24)[0]
  for k in (['seat','wrist'] if c=='seat' else ['rise']):
   X=np.load(P/f'data/{k}.npz')
   for lo,hi,label in windows[k]:
    ix=np.arange(lo-1,hi);sel=np.flatnonzero((X['frames']>=lo)&(X['frames']<=hi))
    for side,u in enumerate('LR'):
     h,t,w,v=(xyz[j+u][ix]*1000 for j in ['hip','knee','hand','index'])
     ctr=(w+v)*.5
     r=radial(ctr,h,t);rw=radial(w,h,t)
     # Compare in a femur-based frame, orthogonalized with the pelvis. Source is a skeleton.
     z=unit(t-h);x=unit((xyz['hipL']-xyz['hipR'])[ix])
     y=unit(np.cross(z,x));x=unit(np.cross(y,z))
     coords=mv(np.stack([x,y,z],axis=1),ctr-h)
     speeds=norm(np.diff(coords,axis=0),axis=1)
     R={}
     for st in ['anim_orig','anim']:
      a=X[st][sel,:,4:].astype(float)*1000
      H,K,W,F=[a[:,j] for j in (101+8*side,103+8*side,41+27*side,42+27*side)]
      R[st]=radial((W+F)*.5,H,K),radial(W,H,K)
     ph='free' if side==0 and label in ['support','slide'] else label
     rows.append(dict(clip=k,lo=lo,side=u,phase=ph,src_median_radial_mm=np.median(r),
      src_median_step_mm=np.median(speeds),src_peak_step_mm=max(speeds),
      src_start_radial_mm=r[0],src_end_radial_mm=r[-1],
      src_center_wrist_mm=rw[4],A_center_wrist_mm=R['anim_orig'][1][4],B_center_wrist_mm=R['anim'][1][4]))
     for j,f in enumerate(ix):
      details.append(dict(clip=k,frame=f+1,side=u,phase=ph,cmu=meta['source'],source_idx=meta['inclusive'][0]+5*f,
       src_radius_mm=r[j],src_step_mm=speeds[j] if j<len(speeds) else '',src_wrist_mm=rw[j],
       A_radius_mm=R['anim_orig'][0][j],B_radius_mm=R['anim'][0][j],A_wrist_mm=R['anim_orig'][1][j],B_wrist_mm=R['anim'][1][j]))
 assert s==refs()
 table(P/'data/source.csv',details);table(P/'data/intent.csv',rows)
if __name__=='__main__':run()
