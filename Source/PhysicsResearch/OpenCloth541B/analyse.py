from pathlib import Path
import numpy as np,pandas as pd,sys
root=Path(__file__).resolve().parent
def load(tag,step):
 return pd.concat([pd.read_csv(p)for p in (root/'Results').glob(tag+'_'+str(step)+'_*.csv')if p.stat().st_size],ignore_index=True).set_index('fr').sort_index()
def compare(tag='T1',step='8'):
 a=load('B1',step);b=load(tag,step);idx=a.index.intersection(b.index);a=a.loc[idx];b=b.loc[idx]
 print('frames',len(idx),idx.min(),idx.max())
 for k in b:
  if k not in a:print(k,'max',b[k].max());continue
  if k.endswith('_offset')or k.split('_')[-1] in ['p95','p99','hi','mse'] or k=='vf':continue
  x=b[k]-a[k];z=x[x!=0]
  if len(z):print(k,'changed',len(z),'min / max',int(z.min()),int(z.max()),'fresh',sum((a[k]==0)&(b[k]>0)),'more',sum(z>0),'first',z.index[0])
 print('gap',a.vf.min(),b.vf.min(),'under1',sum(b.vf<1),'mid',sum(a.out_mid>0),sum(b.out_mid>0))
 for case in [a,b]:
  print('sleeve metrics',[(h,round(case[['0938_'+h,'0939_'+h]].to_numpy().mean(),6))for h in ['mse','p95','p99','hi']])
 print('peak offset',[(k,round(float(b[k+'_offset'].max()),3))for k in ['0938','0939','out','in','0948','0950','0009','0010']])
if __name__=='__main__':compare(*sys.argv[1:])