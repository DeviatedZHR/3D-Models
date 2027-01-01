from skin import *
import sys
for arg in sys.argv[1:] or ['auto']:
 union=0
 for f in (root/'QA'/arg/'dev').glob('*.npz'):
  if '-' in f.stem:continue
  x=np.load(f);v=x['views'];m=v[:,:,:,0].max(2)
  union+=(m[:,:8]>=12).any(1).sum()
  print(f.stem,len(m),(m>=12).sum(0), 'union',(m[:,:8]>=12).any(1).sum(),'fold',x['folds'].mean(0).round(1),'d/acc',int(x['dmax'].max()),int(x['dacc'].max()))
  r,b=matrices(read(f.stem))
  for k in [0,4,5,7]:
   a=v[:,k];idx=a[:,:,0].argmax(1);q=a[np.arange(len(a)),idx];use=q[:,0]>=12
   if not use.any():continue
   loc=((q[use,None,1:]/q[use,None,:1]*.001-b[use,1:2])@r[use,1]+bind[1])[:,0]
   print(k,(np.percentile(loc,[50],axis=0)*1000).astype(int).tolist(),int(q[:,0].max()),int(np.argmax(q[:,0])))
 print(arg,union)
