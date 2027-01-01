exec(open(__file__.replace('light.py','scene.py'),encoding='utf-8-sig').read())
g=b.data.node_groups['34 · 光照方向']
for n in g.nodes:
 print(n.type,n.name,[(p.name,list(p.default_value) if p.type in ('VECTOR','RGBA') else p.default_value) for p in n.inputs if hasattr(p,'default_value') and not p.is_linked],[(p.name,list(p.default_value) if p.type in ('VECTOR','RGBA') else p.default_value) for p in n.outputs if hasattr(p,'default_value')])
print([(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in g.links])
