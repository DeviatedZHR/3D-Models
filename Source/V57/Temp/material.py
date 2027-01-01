from pathlib import Path
text=(Path(__file__).resolve().parents[1]/'Tools/identity.py').read_text('utf8')
text=text.replace('materials,slots = material_data()',"""materials,slots=material_data()
    m=next(t for t in B.materials if '0935 / 月白细缎' in t.name)
    print('sample',m.name,s.camera,s.render.resolution_x,s.render.resolution_y,flush=True)
    sockets={(n.name,l,i.identifier):value(getattr(i,'default_value',None)) for n in m.node_tree.nodes for l,so in [('in',n.inputs),('out',n.outputs)] for i in so}
    return materials,sockets""")
text=text.split('def changed(k):')[0]
exec(text)
print('diff',[k for k in a[0] if a[0][k]!=b[0][k]][:4])
print('sockets',[(k,x,b[1][k])for k,x in a[1].items()if x!=b[1][k]][:6])
