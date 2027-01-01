from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
saved=next((ROOT541/'Temp/rev7').glob('*.blend'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(saved).startswith('3c665ed7')
def grab(path):
 s,o=load541('B1',path)
 b16.activate(s,171);C.view_layer.update();d={}
 for k in ('0937','0940','0943'):
  ob=o[k];me=ob.data
  for uv in me.uv_layers:
   a=np.empty((len(me.loops),2),'f');uv.data.foreach_get('uv',a.ravel())
   d[k+'UV:'+uv.name]=a
  d[k+'loops']=np.array([t.vertex_index for t in me.loops])
  d[k+'raw']=np.array([v.co[:]for v in me.vertices])
  for i,m in enumerate(me.materials):
   d[k+str(i)+'color']=np.array(m.diffuse_color[:])
   for node in m.node_tree.nodes:
    if node.type=='TEX_IMAGE'and node.image:
     d[k+str(i)+node.name+'Image']=np.array([node.image.name,hashlib.sha256(node.image.packed_file.data).hexdigest()])
    for j,sock in enumerate(node.inputs):
     if sock.type=='RGBA' and not sock.is_linked:d[k+str(i)+node.name+'color'+str(j)]=np.array(sock.default_value[:])
  if k=='0937':
   a=np.empty((len(me.vertices),3),'f');me.attributes['V523_Roll'].data.foreach_get('vector',a.ravel());d['sheen']=a
  if k=='0940':
   a=np.empty((len(me.loops),3),'f');me.attributes['KS541_Grain'].data.foreach_get('vector',a.ravel());d['weave']=a
 return d
a,b=grab(saved),grab(out)
z=np.load(ROOT541/'Tools/fitSheen.npz')
flag=z['change'][z['ix']]
u=np.array(a['sheen'],copy=True);u[flag,0]=z['value'][z['ix'][flag]]
assert np.array_equal(u,b['sheen'])
weave=np.load(ROOT541/'Tools/fitWeave.npz')
assert np.array_equal(weave['orig_attribute'],a['weave']) and np.array_equal(weave['attribute'],b['weave'])
assert set(a)==set(b)
changed=sorted(k for k in a if not np.array_equal(a[k],b[k]))
assert changed==['sheen','weave'],changed
d=dict(sha256=sha(out),reference=sha(saved),objects=['0937','0940','0943'],layers=sum(1 for k in a if 'UV:'in k),unchanged_checks=len(a)-len(changed),changed=changed,sheen_changed_vertices=int(np.count_nonzero((a['sheen']!=b['sheen']).any(1))),grain_changed_corners=int(np.count_nonzero((a['weave']!=b['weave']).any(1))),method='Original mesh positions and loop indices, all UV maps, material diffuse colors, packed image bytes and unlinked color socket defaults compared to the immediately prior saved file. Two layer changes checked against the static payloads.')
print(d,flush=True)
(ROOT541/'Audit/cloth541fitlock.json').write_text(json.dumps(d,indent=1),'utf8')
