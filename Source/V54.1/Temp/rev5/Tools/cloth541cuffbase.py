from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
m=o['0941'].data.materials[0];im=m.node_tree.nodes['Image Texture'].image
(ROOT541/'Temp/clothcuff-source.png').write_bytes(im.packed_file.data)
for n in m.node_tree.nodes:
 if n.parent is not None: continue
 print(n.name,n.type,[(x.name,[(l.from_node.name,l.from_socket.name)for l in x.links])for x in n.inputs if x.is_linked])

