import numpy as np,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def grain(k,old):
 a=(R.parent/'V54/Temp'/f'{k}.npz' if old else R/'Temp'/f'cloth_{k}.npz')
 if not old and k=='0937':a=R/'Temp/cloth_G0937.npz'
 if not old and (R/'Temp'/f'clothFormal_{k}.npz').is_file():a=R/'Temp'/f'clothFormal_{k}.npz'
 d=np.load(a)
 f=d['idx'];p=d['p'][d['li']][f]
 chartkey=str(d['atlas_tag']) if 'atlas_tag'in d else k;chart=np.load(R/'Temp'/f'clothUV_{chartkey}.npz');axis=chart['axis']
 uv=(np.load(R.parent/'V54/Temp'/f'{k}_atlas.npy') if old else chart['uv'])[f]
 if not old and k!='0937':uv=np.load(R/'Tools/fitWeave.npz' if k=='0940' and 'chest_fit'in d and bool(d['chest_fit']) else (R/'Tools'/f'static{k}.npz') if ('static_fit'in d and bool(d['static_fit'])) else (R/'Temp'/f'clothFlow_{chartkey}.npz'))['attribute'][f][:,:,:2].astype('d')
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
data={}
for k in 'Dress 0940 0938 0939 0935 0936 0941 0942 0937 0948 0949 0950'.split():
 data[k]={'B1':grain(k,False)}
 if k in ('Dress','0940'):data[k]['A1']=grain(k,True)
 print(k,[(t,d['quantiles_50_90_95'],d['area_within15'])for t,d in data[k].items()])
(R/'Audit/cloth541grain.json').write_text(json.dumps(data,indent=1),'utf8')
