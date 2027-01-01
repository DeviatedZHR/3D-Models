from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
exec(tool('chainprobe').split("exec(tool('mesh'))")[1].split("v,t=P")[0])
sample(354)
J={k:P(k) for k in ['0941','0940','0942','0953','0935','0936','0972']}
if detail==1:
 exec(tool('wrists'));install_wrists(s)
for f in list(range(401,407))+list(range(412,419)):
 sample(f)
 for a,b,sg in [('0941','0940',1),('0942','0953',-1)]:
  v=P(a)[0];w=P(b)[0];t=J[a][1];u=J[b][1];bt=bvh(w,u)
  h=bvh(v,t).overlap(bt)
  if h:
   i,k=np.array(h).T;ix=np.unique(t[i]);iy=np.unique(u[k])
   ds=[]
   for n in range(16):
    o=v.copy();o[:,0]+=sg*.001*n
    ds.append(len(bvh(o,t).overlap(bt)))
    if not ds[-1]:break
   print(f,a,len(h),ix.tolist(),iy.tolist(),ds)
   print(coords(J[a][0][ix].mean(0)),coords(v[ix].mean(0)),coords(w[iy].mean(0)))
   for j in ix[:4]:
    q=bt.find_nearest(tuple(v[j]));print(j,coords(v[j]),coords(q[0]),coords(q[1]),round((Vector(v[j])-q[0]).dot(q[1])*1000,2))
  if a=='0942' and f>=412:
   p=w[5158];q=bvh(v,t).find_nearest(tuple(p));print(f,coords(p),coords(p-q[0]),round(q[-1]*1000,3))
