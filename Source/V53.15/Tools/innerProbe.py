import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path('../V53.14/Tools').resolve()))
from b14 import *
sc,oo,src=get14('B1')
activate(sc,171);o=oo['Dress']
print('world',sc.world.name,sc.world.use_nodes);print([(z.name,z.type,list(z.location),z.data.energy)for z in sc.objects if z.type=='LIGHT']);print('nodes',[(x.name,x.type) for x in sc.world.node_tree.nodes ])
from studio535 import shot,engine
import inspect;print(inspect.getsource(rr.camera));print(inspect.getsource(mat))
