from pathlib import Path
exec((Path('D:/model/V60/Tools')/'base.py').read_text('utf8').replace("base=Path(__file__).resolve().parents[1]","base=Path('D:/model/V60')"))
exec(tool('cloth60'))
from mathutils.bvhtree import BVHTree
def points(ob):
 o=evaluate(ob);m=o.data
 W=np.array(o.matrix_world);v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 return v@W[:3,:3].T+W[:3,3]
def tris(ob):
 o=evaluate(ob);t=np.empty((len(o.data.loop_triangles),3),'i');o.data.loop_triangles.foreach_get('vertices',t.ravel())
 return t
wings='0612 0635 0658 0681 0704 0729 0752 0775 0798 0821'.split()
clothes=['0940','Dress','Cascade','Turn','Middle']
objects={k:obj(k) for k in wings+clothes if k!='Dress'}
objects['Dress']=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
frame_set=[354,4350,4414,4436,4452,4465,4471,4476,4487,4497,4500,4505,4511,4517,4524,4530,4546,4553,4560,4580,4613,4676,4727,4738,4778,4877]
tri={k:tris(o) for k,o in objects.items()}
def sample(v):
 s.frame_set(v);update()
 p={k:points(o) for k,o in objects.items()}
 bv={k:BVHTree.FromPolygons(p[k].tolist(),tri[k].tolist(),all_triangles=True)for k in p}
 h={a+'-'+b:len(bv[a].overlap(bv[b])) for a in wings for b in clothes+wings if b in clothes or a<b}
 for k in wings:
  hits=bv[k].overlap(bv['0940'])
  if hits:
   inds=np.array(hits)[:,0];ids=tri[k][inds].ravel()
   pts=p[k][ids]
   key=next(g.index for g in objects[k].vertex_groups if 'Wing' in g.name)
   ww=[sum(g.weight for g in objects[k].data.vertices[int(i)].groups if g.group==key) for i in ids]
   print('bound',v,k, round(pts[:,2].min(),3),round(pts[:,2].max(),3),round(min(ww),3),round(max(ww),3),round(p[k][:,2].min(),3),round(p[k][:,2].max(),3),flush=True)
 return p,{k:v for k,v in h.items()if v}
samples={v:sample(v)for v in frame_set}
initial=install_cloth60()
out={}
for v in frame_set:
 a,h=samples[v];b,j=sample(v)
 d={k:1000*np.linalg.norm(a[k]-b[k],axis=1)for k in a}
 out[v]=dict(delta_mm={k:float(round(t.max(),4))for k,t in d.items()},source_hits=h,changed_hits=j)
 print(v,round(d['Dress'].max(),3),round(max(d[k].max()for k in wings),3),h,j,flush=True)
(base/'Audit/clothWingPairs.json').write_text(json.dumps(dict(params=initial,results=out),indent=1),'utf8')

