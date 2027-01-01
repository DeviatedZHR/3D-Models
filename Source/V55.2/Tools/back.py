from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
exec((base/'Tools/sculpt.py').read_text('utf8').split('# Sweep meshes')[0])
def field(o):
 ev=evaluate(o);m=ev.data;m.calc_loop_triangles()
 p=np.array([ev.matrix_world@v.co for v in m.vertices])*1000.
 return BVHTree.FromPolygons(p.tolist(),[f.vertices[:] for f in m.loop_triangles],all_triangles=True)
hair=field(obj('0538'));locks=field(obj('F1.SideLocks'));sleeve=field(obj('0974'))
def side(hair,locks,u):
 print('Side',u,'Y',list(range(-70,71,10)))
 for z in range(1640,1400,-10):
  k=[]
  for y in range(-70,71,10):
   hits=[m.ray_cast(Vector((u*240,y,z)),Vector((-u,0,0)),238)[0] for m in (hair,locks)]
   ts=[int(abs(h.x)+.5) if h else 0 for h in hits]
   k.append(str(max(ts))+('s' if ts[1]>ts[0] else ''))
  print(z,' '.join(k))
for u in [-1,1]:
 print('side',u)
 for z in range(1640,1409,-10):
  hits=[hair.ray_cast(Vector((u*x,230,z)),Vector((0,-1,0)),220)[0] for x in range(0,131,10)]
  print(z,' '.join(str(int(h.y)) if h else '-' for h in hits))
