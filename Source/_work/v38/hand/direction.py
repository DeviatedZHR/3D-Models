import pathlib
src=pathlib.Path(__file__).with_name('validate.py').read_text(encoding='utf-8-sig').split('fs=')[0]
exec(src)
dirs=[]
for i in range(192):
 z=(i+.5)/96-1.;r=(1.-z*z)**.5;dirs.append(Vector((r*np.sin(i*2.39996),r*np.cos(i*2.39996),z)))
out=[]
for f in (1,727,732,738,833,835,859,941,960):
 s.frame_set(f)
 for l in parts:
  P=[pos(o)for o in l]
  T=[BVHTree.FromPolygons(X.tolist(),F[o],all_triangles=True)for X,o in zip(P,l)]
  ab=T[1].overlap(T[3])
  if not ab: continue
  V=[]
  for m,n in [(1,3),(3,1)]:
   seen=set()
   for a,b in ab:
    face=F[l[m]][a if m==1 else b]
    for u,v1 in zip(face,face[1:]+face[:1]):
     if tuple(sorted([u,v1]))in seen:continue
     seen.add(tuple(sorted([u,v1])))
     start=Vector(P[m][u]);dif=Vector(P[m][v1])-start
     pt,_,_,_=T[n].ray_cast(start,dif.normalized(),dif.length)
     if pt is not None:V.append(pt)
  vis=[]
  for pt in V:
   axis=(B['DEF-Wrist.'+l[1].name[-1]].head-B['DEF-Forearm_1.'+l[1].name[-1]].head).normalized()
   vis.extend(float(di.dot(axis))for di in dirs if all(tr.ray_cast(pt+di*.01,di,300)[0]is None for tr in T))
  print(f,l[1].name[-1],len(V),min(vis or [0]),max(vis or [0]),np.mean(vis))
  out.append((f,l[1].name[-1],vis))
(v/'direction.json').write_text(json.dumps(out,indent=1))


