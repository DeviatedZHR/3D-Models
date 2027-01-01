from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
def P(k):
 o=evaluate(get(k))
 v,t=surface(k);m=np.array(carrier.matrix_world.inverted()@o.matrix_world)
 return v@m[:3,:3].T+m[:3,3],t
v,t=P('0953')
idx=5158
cluster={idx}
for j in range(30):
 cluster.update(set(t[np.isin(t,list(cluster)).any(1)].ravel().tolist()))
print("piece",len(cluster),min(cluster),max(cluster),coords(v[list(cluster)].min(0)),coords(v[list(cluster)].max(0)))
ix=np.flatnonzero(np.linalg.norm(v-v[idx],axis=1)<.04)
print('adjacent',len(ix),len(set(ix)-cluster),coords(v[idx]))
for f in [354,264,270,276,390,414,540,546,863,870,1900,2003,2030,2128,2318]:
 sample(f);u,t1=P('0942');w,t2=P('0953');b=bvh(u,t1)
 l,n,_,d=b.find_nearest(tuple(w[idx]))
 shift=np.array([1.,0,0])
 for j in range(16):
  v=w.copy();v[list(cluster)] += .001*j*shift
  if not b.overlap(bvh(v,t2)):break
 print(f,coords(w[idx]),coords(l),round(d*1000,2),round(nearest(w[list(cluster)],b).min()*1000,3),j)
