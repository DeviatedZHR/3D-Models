"""D v1. B anchors. Tapered A upper-arm radii and C thigh sections, source positions in m."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
root=out.parents[1]
sys.path.insert(0,str(root/'V51'/'Tools'))
from forms import ramp,area,vol,length,measure,field
def save(n,d): (out/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def build():
 a=root/'V51/Audit';s=np.load(a/'shapes.npz')
 mg=np.load(a/'game-rest.npz');f,r=mg['tri'],mg['r']
 o,b,c,slim=[s[k].astype(float)*1000 for k in 'OBCA']
 assert len(b)==18319 and np.array_equal(mg['q'],s['O'])
 x,y,z=o.T;sign=np.sign(x);u=np.abs(x)
 t=.677*(u-100.5)-.736*(z-1328.6)
 # Blend only A's radial section: A-B displacement minus the motion of the upper-arm centre.
 ref=np.column_stack((100.5+.677*t-.736*6*ramp(t,10,115),np.full(len(x),24.),1328.6-.736*t-.677*6*ramp(t,10,115)))
 shift=field(ref,'A')-field(ref,'B');shift[:,0]*=sign
 arm=.60*ramp(t,60,108)*ramp(t,225,159)*np.isin(r,[4,5])
 blend=slim-b-shift
 # Discard tangential displacement along the arm.
 axis=np.column_stack((.677*sign,0*x,0*x-.736));axis/=length(axis)[:,None]+1e-20
 blend-=axis*np.sum(blend*axis,axis=1)[:,None]
 thigh=.26*ramp(z,594,706)*ramp(z,837,760)*np.isin(r,[10,11])
 lower=c-b;lower[:,2]=0
 delta=arm[:,None]*blend+thigh[:,None]*lower
 d=((b+delta)*.001).astype('<f4')
 change=np.any(s['B']!=d,axis=1)
 assert not np.any(change&~np.isin(r,[4,5,10,11]))
 assert np.array_equal(d[np.isin(r,[10,11]),2],s['B'][np.isin(r,[10,11]),2])
 p=d.astype(float)*1000
 g=s['guide_B'];levels=field(np.column_stack([np.zeros(5),np.zeros(5),[1240,1125,942,744,416]]),'B')[:,2]
 sections={n:measure(p,f,r,h,reg)for n,h,reg in zip(['rib','waist','pelvis','thigh','calf'],levels,[[1,2],[2],[2,3],[10],[12]])}
 def upper(q):
  # Slice passing through B's upper-arm midpoint, normal to shoulder-elbow.
  ax=g[39]-g[37];ax/=length(ax);vx=np.cross([0.,1.,0.],ax);vx/=length(vx);vy=np.cross(ax,vx)
  return measure((q-g[38])@np.array([vx,vy,ax]).T,f,r,0,[4])
 aa=area(p,f);ab=area(b,f);ao=area(o,f)
 def face(base):
  return dict(nonpositive_dot=int(np.sum(np.sum(aa*base,axis=-1)<=0)),area_ratio_min_max=np.round(np.percentile(length(aa)/length(base),[0,100]),5).tolist())
 assert face(ab)['nonpositive_dot']==face(ao)['nonpositive_dot']==0
 assert np.all(np.isfinite(p))
 np.save(out/'D.npy',d,allow_pickle=False)
 stats=dict(section=sections,level=levels.round(2).tolist(),shoulder_span=round(float(g[37,0]*2),2),hip_z=round(g[101,2],2),knee_z=round(g[103,2],2),volume_rel=round(100*(vol(p,f)/vol(o,f)-1),3),upper_arm_B_midpoint_B=upper(b),upper_arm_B_midpoint_D=upper(p),relative_to_B_pct=round(100*(vol(p,f)/vol(b,f)-1),3),max_delta_B_mm=round(float(length(p-b).max()),4),face_stats_vs_B=face(ab),face_stats_vs_O=face(ao),edited_vertices=int(change.sum()),regions={int(i):int(np.sum(change&(r==i)))for i in np.unique(r[change])},unchanged_elsewhere=True,storage='float32 metres, same vertex order as B; sections and levels in mm',input_sha256=digest(a/'shapes.npz'),D_sha256=digest(out/'D.npy'))
 assert all(sections[k]==read(a/'dimensions.json')['B']['section'][k] for k in ['rib','waist','pelvis','calf'])
 print(stats)
 save('dimensions.json',stats)
if __name__=='__main__':build()
