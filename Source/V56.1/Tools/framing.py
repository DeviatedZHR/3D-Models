from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('dolly'))
s.frame_set(354);update()
m=evaluate(obj('0972'))
ids=[v.index for v in m.data.vertices if any(m.vertex_groups[g.group].name.startswith(('DEF-Wrist','DEF-Finger')) for g in v.groups)]
bounds=[]
for i in range(260):
 s.frame_set(first+i)
 a,b,p,e=frame(i);R=Euler((radians(90-e),0.,radians(a)),'XYZ').to_matrix()
 ob=evaluate(obj('0972'));v=np.empty((len(ob.data.vertices),3),'f');ob.data.vertices.foreach_get('co',v.ravel())
 mat=np.array(ob.matrix_world)
 cut=(v[ids]@mat[:3,:3].T+mat[:3,3]-p)@np.array(R)/np.array([.75*b,b,b])
 bounds.append([cut[:,0].min(),cut[:,0].max(),cut[:,1].max(),cut[:,1].min()])
a=np.asarray(bounds)
print('limits',a.min(0),a.argmin(0),a.max(0),a.argmax(0))
print('exceed',np.where(np.any(a[:,:3]*[-1,1,1]>.47,axis=1))[0])
