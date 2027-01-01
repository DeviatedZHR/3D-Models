from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh')); sample(354)
for ob in s.objects:
 if ob.type!='MESH' or ob.hide_render:continue
 o=evaluate(ob)
 if not len(o.data.vertices):continue
 W=np.asarray(o.matrix_world);p=np.empty((len(o.data.vertices),3),'f')
 o.data.vertices.foreach_get('co',p.ravel());p=p@W[:3,:3].T+W[:3,3]
 h=p[(abs(p[:,0])<.06)&(p[:,1]<-.016)&(p[:,2]>1.302)&(p[:,2]<1.433)]
 if len(h)>2:print(ob.name,len(p),len(h),np.round(p.min(0)*1000,2),np.round(p.max(0)*1000,2),[m.name for m in ob.data.materials if m][:2],flush=True)
 if 'Dress' in ob.name or '白裙' in ob.name:
  print('panels',ob.name,[m.name for m in ob.data.materials if m],list(ob.data.attributes.keys()),flush=True)
for code in ('0010','0422','0423'):
 print('keys',code,list(obj(code).data.shape_keys.key_blocks.keys())[:58])
D=get('Dress');print('mods',[(m.name,m.type)for m in D.modifiers],flush=True)
m=D.data;v=np.array([p.co for p in m.vertices]);tri=np.array([p.vertices[:] for p in m.loop_triangles])
seen=set();adj={i:set() for i in range(len(v))}
for a,b in (e.vertices[:] for e in m.edges):adj[a].add(b);adj[b].add(a)
for i in adj:
 if i in seen:continue
 stack=[i];part=set()
 while stack:
  j=stack.pop()
  if j not in part:part.add(j);stack+=list(adj[j]-part)
 seen.update(part)
 if len(part)<5:continue
 pp=v[list(part)]*1000
 print('panel',len(pp),min(part),max(part),np.round(pp.min(0),1),np.round(pp.max(0),1))
np.savez(base/'Temp/design.npz',v=v,tri=tri)
