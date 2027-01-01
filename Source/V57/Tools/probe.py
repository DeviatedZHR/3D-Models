from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
sample(354)
p,t=surface("Dress");b,u=surface("0972")
if detail&8:
 ns={'__name__':'sweep','__file__':str(base/'Tools/guard.py')}
 exec(tool('sweep'),ns);ns['install_sweep'](s)
for frame in [int(a) for a in args[3:]]:
 sample(frame)
 def pts(n):
  v,_=surface(n);m=np.array(carrier.matrix_world.inverted()@evaluate(get(n)).matrix_world)
  return v@m[:3,:3].T+m[:3,3]
 v=pts('Dress');w=pts('0972')
 tr=bvh(w,u);hits=bvh(v,t).overlap(tr)
 print(frame,len(hits),coords([w[[i,j]].mean(0)for i,j in [(6080,6288),(2314,2194),(8751,8631)]]))
 if hits:
  ix=np.unique(t[np.array(hits)[:,0]])
  for z in (.74,.83,.89,.95,1.,1.06,1.12):
   a=ix[(p[ix,2]>z)&(p[ix,2]<=z+(.09 if z==.74 else .06))]
   if len(a):
    q=[tr.find_nearest(tuple(v[i]))for i in a]
    gaps=np.array([np.dot(n,v[i]-l)for i,(l,n,_,_)in zip(a,q)])
    i=gaps.argmin()
    print(' ',len(a),coords(p[a].min(0)),coords(p[a].max(0)),coords(v[a[i]]),coords(q[i][1]),round(gaps[i]*1000,2))

print([(a.frame,a.name)for a in s.timeline_markers if a.frame<535])
