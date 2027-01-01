"""V52.16 front-view opening. Follow the visible side gap up from the waist.
Rows at 1 mm, largest clear span >= 3 mm, merged across all depths.
It measures a hole in projection, not an anatomical point or stitched seam.
"""
from pathlib import Path
import numpy as np,json
D=Path(__file__).resolve().parents[1]
def sections(tri,z,sg=-1):
 t=tri[(tri[:,:,2].min(1)<=z)&(tri[:,:,2].max(1)>z)]
 a=t.reshape(-1,3);b=np.roll(t,1,axis=1).reshape(-1,3)
 j=(a[:,2]>z)!=(b[:,2]>z)
 u,v=a[j],b[j]
 xx=sg*(u[:,0]+(v[:,0]-u[:,0])*(z-u[:,2])/(v[:,2]-u[:,2]))
 rr=np.sort(xx.reshape(-1,2),1)
 r=[]
 for a,b in rr[rr[:,0].argsort()]:
  if b<20:continue
  if not r or a>r[-1][1]+.05:r.append([max(20,a),b])
  else:r[-1][1]=max(r[-1][1],b)
 return r

def opening(k,folder):
 ref=k in ('D','X')
 p=folder/('refs'+k+'.npz' if ref else k+'.npz')
 if ref and not p.exists():p=D.parent/'V52.14'/'Temp'/p.name
 with np.load(p) as d:
  if ref:
   v=d['v'][1]
   use=np.isin(d['part'],[9,10,11,12,13])
  else:
   with np.load(folder/f'natural{k}.npz') as n:
    v=n['v'].reshape((-1,len(d['part']),3))[0]
   use=np.isin(d['ids'][d['part']],['0938','0939','0940','0972','Dress','0935','0936','0937','0943'])
  f=d['f'];q=v[f[use[f[:,0]]]]
 q=q[(q[:,:,2].max(1)>=1140)&(q[:,:,2].min(1)<=1265)&(abs(q[:,:,0]).min(1)<295)]
 out={}
 for side,sg in [('R',-1),('L',1)]:
  top=None
  for z in range(1140,1266):
   r=sections(q,z,sg)
   gap=max((c-b for (_,b),(c,_) in zip(r,r[1:]) if 75<b<165 and c<185),default=0.)
   if gap<3.:break
   top=z
  out[side]=top
 return out
if __name__=='__main__':
 value={k:opening(k,D/'Temp') for k in ['C0','C1','C2','C3','D','X']}
 (D/'Audit').mkdir(exist_ok=True)
 (D/'Audit'/'opening.json').write_text(json.dumps(value,indent=2),encoding='utf8')
 print(value)

