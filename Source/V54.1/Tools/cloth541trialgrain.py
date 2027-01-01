import numpy as np,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def grain(k,old):
 a=(R.parent/'V54/Temp'/f'{k}.npz' if old else R/'Temp'/f'cloth_{k}.npz')
 if not old and k=='0937':a=R/'Temp/cloth_G0937.npz'
 if not old and (R/'Temp'/f'clothtrial_{k}.npz').is_file():a=R/'Temp'/f'clothtrial_{k}.npz'
 d=np.load(a)
 f=d['idx'];p=d['p'][d['li']][f]
 chart=np.load(R/'Temp'/f'clothUV_{k}.npz');axis=chart['axis']
 uv=(np.load(R.parent/'V54/Temp'/f'{k}_atlas.npy') if old else chart['uv'])[f]
 if not old and k!='0937':uv=np.load(R/'Temp'/f'clothFlow_{k}.npz')['attribute'][f][:,:,:2].astype('d')
 a=p[:,1:]-p[:,0:1];b=uv[:,1:]-uv[:,0:1]
 n=np.cross(a[:,0],a[:,1]);area=np.linalg.norm(n,axis=1)/2
 n/=area[:,None]*2
 dr=axis-(n@axis)[:,None]*n
 lens=np.linalg.norm(dr,axis=1);dr/=lens[:,None]+1e-16
 v=(np.linalg.inv(b)@a)[:,1];v/=np.linalg.norm(v,axis=1)[:,None]+1e-16
 angle=np.arccos(np.clip(abs((v*dr).sum(1)),0,1))*180/np.pi
 w=area*(lens>.25)
 ii=np.argsort(angle);cdf=np.cumsum(w[ii])/w.sum()
 return dict(measurement='direction of the V axis lifted onto each triangle compared with stationary target projected into its tangent plane. Area weighted; disregard near-normal targets whose projected vector is shorter than 0.25',axis=axis.tolist(),quantiles_50_90_95=np.interp([.5,.9,.95],cdf,angle[ii]).round(3).tolist(),area_within15=round(100*w[angle<15].sum()/w.sum(),3),coverage=round(100*w.sum()/area.sum(),3))
print(grain('Dress',False))
k='Dress'
d=np.load(R/'Temp/clothtrial_Dress.npz');f=d['idx'];p=d['p'][d['li']][f]
chart=np.load(R/'Temp'/f'clothUV_{k}.npz')
for typ in ('chart','flow'):
 xy=chart['uv'][f] if typ=='chart'else np.load(R/'Temp'/f'clothFlow_{k}.npz')['attribute'][f][:,:,:2]
 dp=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2)
 du=np.linalg.norm(xy-np.roll(xy,1,axis=1),axis=2)*chart['res']/chart['ppm']
 print(typ,'extra UV/geo',np.percentile((du/dp)[18593:],[0,1,5,50,95,99,100]))

