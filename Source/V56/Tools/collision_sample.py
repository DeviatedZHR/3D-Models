from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
keys=['0938','0937','0972','Dress','0940','0942','0953']
sample(354);r={k:surface(k)[0]for k in keys}
for k in keys:print(k,coords(r[k].min(0)),coords(r[k].max(0)),[a.name for a in evaluate(get(k)).data.attributes if a.data_type=='FLOAT_VECTOR'])
for a in ['0937','Dress']:
 q=evaluate(get(a)).data
 v=np.array([i.vector for i in q.attributes['U1_seamrest' if a=='0937' else 'P1_garment'].data]);print('ref',a,coords(v.min(0)),coords(v.max(0)))
for sg in [1,-1]:
 p=r['0972'];i=np.argmin(np.linalg.norm(p-[sg*.115,-.01,1.32],axis=1));print('refBODY',i,coords(p[i]))
for f in map(int,args[3:]):
 sample(f)
 for a,b in [('0938','0937'),('0942','0953'),('Dress','0972'),('0940','0972')]:
  u,i=surface(a);v,j=surface(b)
  tu=bvh(u,i);tv=bvh(v,j);h=tu.overlap(tv)
  if not h:continue
  p,q=np.array(h).T;A=np.unique(i[p]);B=np.unique(j[q])
  print(f,a,b,len(h),'orig',coords(r[a][A].mean(0)),coords(r[b][B].mean(0)),'now',coords(u[A].mean(0)),coords(v[B].mean(0)))
  if a in ('0938','Dress'):
   key='0937' if a=='0938' else 'Dress'
   q=evaluate(get(key)).data;att=q.attributes['U1_seamrest' if key=='0937' else 'P1_garment']
   print('refTRI',key,coords(np.array([att.data[k].vector for k in (B if a=='0938' else A)]).mean(0)))
  for vv,ii,tree in ((u,A,tv),(v,B,tu)):
   ss=[tree.find_nearest(z)for z in vv[ii]]
   print('mean normal',np.array([x[1]for x in ss]).mean(0).round(3),'signed',np.round(sorted((Vector(vv[k])-pos).dot(n)*1000 for k,(pos,n,fi,dist) in zip(ii,ss))[::max(1,len(ii)//4)],2))
