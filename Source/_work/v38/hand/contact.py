import pathlib
src=pathlib.Path(__file__).with_name('validate.py').read_text(encoding='utf-8-sig').split('fs=')[0]
exec(src)
def proj(X):
 x,y,z=X.T
 return .67555*(abs(x)-267.72)-.0347*(y-30.29)-.73658*(z-1147.43)
X0=pos(parts[0][1]);K=proj(X0)
print('forearm site',K.min(),K.max())
out=[]
for f in (1,727,732,738,833,835,859,941,960):
 s.frame_set(f)
 l=parts[0]
 P=[pos(o)for o in l]
 T=[BVHTree.FromPolygons(X.tolist(),F[o],all_triangles=True)for X,o in zip(P,l)]
 ab=T[1].overlap(T[3])
 if not ab: continue
 V=sorted({i for a,b in ab for i in F[l[1]][a]})
 data={}
 for i in V:
  pos0=Vector(P[1][i]);a,n,tri,d=T[3].find_nearest(pos0);data[i]=[float((pos0-a).dot(n)),float(K[i])]
 print(f,'count',len(V),'K',round(K[V].min(),1),round(K[V].max(),1),'signed range',np.round(np.array(list(data.values()))[:,0].min(),3),np.round(np.array(list(data.values()))[:,0].max(),3))
 out.append((f,data))
(v/'contact.json').write_text(json.dumps(out,indent=1))

