import numpy as np,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];R=root.parent/'V53.2/Temp'
def load(k):return dict(np.load(R/(k+'.npz')))
def radial(k,t,s=1,p=None):
 d=load(k);v=d['v'][0].copy() if p is None else p;f=d['f'];m=(d['part']==t)&(s*v[:,0]>0)
 e=np.unique(np.sort(np.concatenate([f[:,[i,j]]for i,j in [(0,1),(1,2),(2,0)]]),1),axis=0);e=e[m[e].all(1)]
 def at(z):
  a,b=v[e].transpose(1,0,2);w=(a[:,2]>=z)^(b[:,2]>=z);a,b=a[w],b[w]
  if not len(a):return np.full(12,np.nan)
  u=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None];u[:,0]*=s
  u=u[:,:2];q=(u.max(0)+u.min(0))/2;span=np.ptp(u,0)/2
  norm=(u-q)/span
  th=np.rad2deg(np.arctan2(norm[:,0],-norm[:,1]))
  return np.interp(np.arange(-150,210,30),th,(np.linalg.norm(norm,axis=1)-1)*span.mean(),period=360)
 return at

x=radial('refsX',9);d=load('R1');body=d['v'][0]
out=dict(method='Left limb, Z=400..700 mm, pitch=5 mm. For each horizontal section use the center of the axis-aligned extents. Divide local X,Y by two half-widths. Interpolate normalized radii at 30 degree intervals. Subtract 1 and multiply by mean half-width. Average absolute difference with the same measurements on X. This is a shape descriptor, not a registration error.',models={})
for k,p in [('R1',None),('V533',np.load(root/'Temp/legpose0.npy'))]:
 g=radial('R1',116,p=p)
 out['models'][k]={f'{lo}-{hi}':round(float(np.mean([abs(g(z)-x(z))for z in range(lo,hi+1,5)])),4)for lo,hi in [(400,700),(400,490),(500,600),(610,700)]}
 out['models'][k]['medial_knee_z560']=round(float(g(560)[3]),4)
out['medial_knee_z560_X']=round(float(x(560)[3]),4)
u=json.loads((root/'Temp/legverify.json').read_bytes())
out['collision']={name:[sum(bool(r[i].get(name))for r in u.values())for i in (0,1)]for name in sorted(set.union(*(set(r[i])for r in u.values()for i in (0,1))))}
print(json.dumps(out,ensure_ascii=False,indent=2));(root/'Temp/legmetric.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
