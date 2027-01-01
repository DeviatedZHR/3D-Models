from pathlib import Path
exec(Path('V55.6/Temp/lining/scan.py').read_text('utf8').split('for f in [171')[0])
for i in [54,951,137,139,420,422,467,468,470,473]:
 ix=np.argmin(np.linalg.norm(rest-rest[i]*[-1,1,1],axis=1));print(i,ix,fit(rest[ix]),flush=True)
dw=np.linalg.norm((rest-[-.108,-.082,1.215])/[.02,.026,.03],axis=1)
w2=1-smooth((dw-.65)/.70)
print('side anchors',[(i,w2[i])for i,j in matches('0940','0943') if w2[i]>.0001],flush=True)
for f in [171,85,215,466,470,471,472,481,482,508]:
 v,m=record(f);ts={k:build(k)for k in m};c=v['0940']
 for i in [137,139,420,422]:
  if f==471:
   p=c[i];q,N,j,d=ts['dress'].find_nearest(p.tolist());print(i,fit(c[i]),fit(np.array(q)-p),np.round(N,2),np.round(1000*(p-np.array(q)).dot(N),2))
 def calc(dx,dy):
  move=(w[:,0]*6.5)[:,None]*[-1,.32,0]+(w[:,1]*.54)[:,None]*[0,-1,0]+(w2[:,None])*[dx,dy,0]
  tt=build('0940',c+move*.001)
  return [len(tt.overlap(ts[n]))for n in ('0972','dress','0939','0943')]+[selftest('0940',tt)]
 rows=[calc(q,p)for q,p in [(0,0),(-.5,-.3),(-1,-.6),(-1.5,-1),(-3,-1.8),(-2,0),(0,-2)]]
 print(f,' '.join('/'.join(map(str,z))for z in rows),flush=True)
