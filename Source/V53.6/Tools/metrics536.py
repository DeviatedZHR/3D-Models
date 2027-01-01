import sys
from pathlib import Path
import numpy as np, json
def fetch(R,trial):
 P=R.parent
 s1=np.load(P/'V53.3/Temp/S1.npz'); names=s1["ids"][s1["part"]]; F=s1["f"]; base=s1["v"][0]
 ft=np.load(P/'V53.4/Temp/result.npz')["f"]; count=len(np.load(P/'V53.5/Temp/body.npy',mmap_mode="r"))
 t=np.load(P/'V53.5/Temp/film.npy',mmap_mode='r')[0]
 if trial: u=np.load(R/'Temp/test0.npz');ubody=np.load(R/'Temp/body536.npy')
 else:
  w=np.load(R/'Temp/film.npy',mmap_mode='r')[0]
  ubody=w[len(base):len(base)+count]
 assert len(ubody)==count
 out={s:{}for s in ('S1','T1','U1')}
 for n,k in [('0972','body'),('Dress','dress'),('0940','coat')]:
  idx=np.where(names==n)[0]
  f=np.searchsorted(idx,F[names[F[:,0]]==n]);out['S1'][k]=(base[idx].astype(float),f)
  if k=='body':out['T1'][k]=(t[len(base):len(base)+count].astype(float),ft);out['U1'][k]=(ubody.astype(float),ft)
  else:out['T1'][k]=(t[idx].astype(float),f);out['U1'][k]=((u[n] if trial else w[idx]).astype(float),f)
  assert len(out['U1'][k][0])==len(out['T1'][k][0])
 return out
def cut(geo,z):
 v,f=geo; t=v[f];sel=(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>z)
 a=t[sel];b=np.roll(a,-1,axis=1);edges=(a[:,:,2]>z)!=(b[:,:,2]>z);a=a[edges];b=b[edges]
 return (a[:,:2]+(b[:,:2]-a[:,:2])*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]).reshape(-1,2,2)

def r(v):return round(float(v),3)
def extrema(c):
 p=c.reshape(-1,2)
 return {'width':r(np.ptp(p[:,0])),'depth':r(np.ptp(p[:,1])),'left':r(-p[:,0].min()),'right':r(p[:,0].max()),'front':r(-p[:,1].min()),'rear':r(p[:,1].max())}
def closed(geo,z):
 limit=125 if z>=1100 else 200
 c=cut(geo,z);inside=np.abs(c[:,:,0])<limit
 assert np.all(inside[:,0]==inside[:,1]),('arm filter crossed torso',z)
 c=c[inside[:,0]]
 d=np.unique(c.reshape(-1,2).round(5),axis=0,return_counts=True)[1]
 assert (d==2).all(),('open contour',z,d.min(),d.max())
 return c
def measure(geo):
 b={}
 for z in [1240,1250]:
  c=closed(geo,z);p=c.reshape(-1,2);d=extrema(c)
  d.update(front_xy=list(map(r,p[np.argmin(p[:,1])])),rear_xy=list(map(r,p[np.argmax(p[:,1])])))
  b['chest'+str(z)]=d
 b['hip880']=extrema(closed(geo,880))
 c=closed(geo,760);x=c[:,:,0];assert (x.min(1)*x.max(1)>0).all()
 vals=[np.ptp(x[x*sg>0])for sg in [-1,1]]
 b['thigh760']=dict(width=r(np.mean(vals)),left_width=r(vals[0]),right_width=r(vals[1]),inner_gap=r(x[x>0].min()-x[x<0].max()))
 c=closed(geo,1100);b['waist1100']=extrema(c)
 b['waist1100']['perimeter']=r(np.linalg.norm(c[:,0]-c[:,1],axis=1).sum())
 return b
def run(R,trial=False):
 v=fetch(R,trial)
 grid=list(range(850,1101,25))
 body={a:measure(t['body'])for a,t in v.items()}
 rows={};summary={}
 for cloth in ('dress','coat'):
  rows[cloth]={}
  for a,t in v.items():
   rows[cloth][a]={z:extrema(cut(t[cloth],z)) for z in grid}
  summary[cloth]={}
  for a in ['T1','U1']:
   def delta(key):
    return np.array([rows[cloth][a][z][key]-rows[cloth]['S1'][z][key] for z in grid])
   summary[cloth][a]=dict(halfwidth_mae=r(np.mean(abs(delta('width')))/2),both_sides_mae=r(np.mean(abs(np.r_[delta('left'),delta('right')]))),depth_mae=r(np.mean(abs(delta('depth')))),width_mae=r(np.mean(abs(delta('width')))))
  summary[cloth]['halfwidth_error_reduction_percent']=r(100*(1-summary[cloth]['U1']['halfwidth_mae']/summary[cloth]['T1']['halfwidth_mae']))
 return dict(units='mm',frame=0,trial=trial,method='Horizontal plane-surface intersections at fixed world Z on F000. S1 triangles from V53.3/Temp/S1.npz. T1 and U1 use matched F000 index layout from evaluated motion and shared V53.4 skin triangles. Arms omitted by split at |X|=125 for chest/waist or |X|=200 for legs. Filtered body sections verified closed. Front is -Y projection and rear is +Y. Depth = rear+front, respective extrema need not lie at equal X. X<0 means image left. Thigh width averages two independent section widths. Dress and 0940 alone, excluding sleeves and decoration. Sampled skirt halfwidth_mae=mean(abs(W-W_S1)/2) over 11 heights; both_sides_mae independently averages 22 absolute silhouette offsets from S1.',body=body,relative_to_S1=summary,rows=rows)
if __name__=='__main__':
 R=Path(__file__).resolve().parents[1];trial='--trial' in sys.argv
 j=run(R,trial)
 for a,d in j['body'].items():
  print(a, 'chest1240/1250 front,rear',[(d['chest'+z]['front'],d['chest'+z]['rear'])for z in ['1240','1250']], 'hip, thigh, waist, girth', [d[n]['width']for n in ('hip880','thigh760','waist1100')]+[d['waist1100']['perimeter']])
 print(j['relative_to_S1'])
 out=(R/'Temp/ref536test.json') if trial else (R/'Audit/dim536.json')
 out.write_text(json.dumps(j,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
