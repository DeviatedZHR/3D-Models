from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
o=obj('0538');ev=evaluate(o)
print([v.name for v in o.vertex_groups])
for p in ((80,95,1520),(-80,95,1520),(61,70,1430),(-61,70,1430)):
 v=min(ev.data.vertices,key=lambda v:(ev.matrix_world@v.co-Vector(p)/1000).length)
 print(p,[(k.group,round(k.weight,3))for k in o.data.vertices[v.index].groups])
