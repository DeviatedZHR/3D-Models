from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh')); sample(354)
D=get('Trim');print('mods',[(m.name,m.type)for m in D.modifiers],flush=True)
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
for n in D.data.materials[0].node_tree.nodes:
 if n.type in ('EMISSION','BSDF_PRINCIPLED','MIX_RGB','MIX_SHADER','VALTORGB','AMBIENT_OCCLUSION'):print(n.name,n.label,[a.default_value[:] if hasattr(a.default_value,'__len__') else a.default_value for a in n.inputs if a.enabled and not a.is_linked and hasattr(a,'default_value')][:3])
a=m.attributes['v53_offset_m'];print(a.data_type)
q=np.array([x.value for x in a.data]);print(np.percentile(q,[0,50,100]))
np.savez(base/'Temp/trim.npz',v=v,tri=tri,dist=q)
