"""Inspect the archived dress coordinates after writing. Pure NumPy, mm."""
from pathlib import Path
import numpy as np,json,hashlib
D=Path(__file__).resolve().parent;R=D.parents[1]
D0=R/'V52.1';A=np.load(D0/'White/white.npz')
p=A['Dress_p'].astype(float)*1000;f=A['Dress_f']
F=np.load(R/'V51.1/Temp/tri.npz')['0972'];P0=np.load(D0/'Mapping/fit-E2.npz')['Game_0972'].astype(float)*1000
loops=np.load(D0/'White/seams.npz')
sha=lambda a:hashlib.sha256(a.read_bytes()).hexdigest()
def cut(p,f,h,axis=2):
 v=p[f];low=v[:,:,axis]<h;v=v[low.any(axis=1)&~low.all(axis=1)]
 a=v.reshape(-1,3);b=v[:,[1,2,0]].reshape(-1,3)
 k=(a[:,axis]<h)!=(b[:,axis]<h)
 a=a[k];b=b[k]
 return (a+(b-a)*((h-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]).reshape(-1,2,3)
def line(L,x,axis=0,target=1):
 a,b=L[:,0],L[:,1];sel=(a[:,axis]<x)!=(b[:,axis]<x);a,b=a[sel],b[sel];return np.sort(a[:,target]+(b[:,target]-a[:,target])*((x-a[:,axis])/(b[:,axis]-a[:,axis])))

def test(name):
 if name=='S2':
  q=p;g=f;P=P0
 else:
  src=D/(name+'.npz')
  ref=json.loads((D/(name+'.json')).read_bytes())
  assert sha(src)==ref['sha256'] and ref['intersections']=={} and ref['tests']==126
  a=np.load(src)
  q=a['Dress_p'].astype(float)*1000;g=a['Dress_f']
  P=np.load(D.parent/'Body'/(name+'.npz'))['Game_0972'].astype(float)*1000
  assert np.array_equal(q[p[:,2]<1166],p[p[:,2]<1166])
  assert np.array_equal(q[loops['waist']],p[loops['waist']])
  assert q.shape==p.shape and g.shape==f.shape
  assert np.array_equal(np.unique(g),np.arange(len(q)))
 output=dict(moved_count=int((q!=p).any(1).sum()),reordered_triangle_rows=np.flatnonzero((f!=g).any(1)).tolist())
 ab,bc,cd=q[g].transpose(1,0,2);n=np.cross(bc-ab,cd-ab);c=(ab+bc+cd)/3
 output['radially_reversed_upper_faces']=int(((c[:,2]>1170)&(c[:,2]<1368)&((n[:,0]*c[:,0]+n[:,1]*(c[:,1]+10))<.0)).sum())
 # Side orthographic gap from extrema of the back surfaces, ignoring accessories and head.
 rF=F[(P[F,2].max(1)>1319)&(P[F,2].min(1)<1384)]
 rg=g[(q[g,2].max(1)>1319)&(q[g,2].min(1)<1384)]
 gaps=[]
 for z in np.arange(1320.,1383.01,.125):
  skin=cut(P,rF,z);rear=cut(q,rg,z).reshape(-1,3);rear=rear[rear[:,1]>0,1]
  gaps.append((float(max(0,rear.min()-skin[:,:,1].max())),float(z)))
 output['peak_side_gap_mm_and_z']=max(gaps)
 for z in [1260,1340,1352]:
  body=cut(P,F,z);dress=cut(q,g,z)
  output['z'+str(z)]={'x35_front_y_body_dress':[float(line(v,35)[0])for v in [body,dress]],'x40_back_y_body_dress':[float(line(v,40)[-1])for v in [body,dress]],'x0_back_y_body_dress':[float(line(v,0)[-1])for v in [body,dress]]}
 for side,ix in [('right',loops['rim1'][:10]),('left',loops['rim2'][27:16:-1])]:
  e=np.diff(q[ix],axis=0);dz=float(e[:,2].min());e=e/np.linalg.norm(e,axis=1)[:,None]
  output['front_'+side]=dict(min_z_step_mm=dz,max_turn_deg=float(np.degrees(np.arccos(np.clip((e[:-1]*e[1:]).sum(1),-1,1))).max()))
  if name!='S2': assert dz>0 and output['front_'+side]['max_turn_deg']<22
 if name!='S2':
  assert output['radially_reversed_upper_faces']==0
  output['body_sha256']=sha(D.parent/'Body'/(name+'.npz'))
  output['outer_sha256']=sha(D.parent/'Shoulder'/(name+'.npz'))
  output['dress_sha256']=sha(D/(name+'.npz'))
 print(name,output['peak_side_gap_mm_and_z'],output['front_right'],output['front_left'],output['moved_count'],output['reordered_triangle_rows'])
 return output
if __name__=='__main__':
 a={k:test(k)for k in ['S2','F1','F2','F3']}
 (D/'sections.json').write_text(json.dumps(a,indent=2),'utf8')

