from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parents[1];T=R/'Temp';M=R/'Audit';S={}
for k in ['P0','P1','P2','P3','X','D']:
 d=np.load(T/(('refs'if k in 'DX' else '')+k+'.npz'));ref=k in 'DX'
 p=d['v'][0];f=d['f'];lab=d['part']==9 if ref else d['ids'][d['part']]=='0972'
 t=p[f[lab[f].all(1)]];a=t.reshape(-1,3).astype('d');b=np.roll(t,1,axis=1).reshape(-1,3).astype('d')
 j=d['joints'][0,d['names'].tolist().index('shoulderL')]
 def section(i,x):
  ix=(a[:,i]>x)!=(b[:,i]>x);c=a[ix];v=b[ix];return c+(v-c)*((x-c[:,i])/(v[:,i]-c[:,i]))[:,None]
 def top(x):
  v=section(0,x);z=v[v[:,2]<1410,2]
  return round(float(z.max()),2) if len(z) and z.max()>1300 else None
 def width(z):
  v=section(2,z);return round(float(np.ptp(v[:,0])),2) if len(v) and k!='D' else None
 S[k]=dict(axisX=round(float(j[0]),2),axisZ=round(float(j[2]),2),width=width(j[2]+20),curve=[[x,top(x)]for x in range(90,156)]if k!='D'else [])
 if not ref:
  base=np.load(T/('natural'+k+'.npz'))['v']
  if k=='P0':
   assert np.array_equal(base[0],np.load(R.parent/'V52.16/Temp/naturalC3.npz')['v'][0])
  for i in [2,3]:
   v=base[i];ids=d['ids'][d['part']];face=v[ids=='0010'];hair=v[ids=='0538']
   chin=float(face[:,2].min())
   S[k]['H'+str(i)]={'width':round(float(np.ptp(face[:,0])),2),'chin':round(chin,2),'height':round(float(hair[abs(hair[:,0])<28,2].max())-chin,2)}
 print(k,S[k]['width'],S[k]['curve'][::20],S[k].get('H2'))
(M/'shoulders.json').write_text(json.dumps(S),'utf8')

