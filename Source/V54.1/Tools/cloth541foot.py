import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
data={'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
for k in ('0938','0939','0941','0942'):
 ob=o[k];m=ob.data
 ev=ob.evaluated_get(C.evaluated_depsgraph_get());mv=ev.data;mv.calc_loop_triangles()
 f=np.array([q.loops[:]for q in mv.loop_triangles]);li=np.array([a.vertex_index for a in mv.loops])
 def seams(a):
  ids=np.unique(a[:,:2],axis=0,return_inverse=True)[1].ravel()
  v=np.stack([li[f],np.roll(li[f],1,1)],2).reshape(-1,2)
  q=np.stack([ids[f],np.roll(ids[f],1,1)],2).reshape(-1,2)
  sort=np.argsort(v,axis=1);v=np.take_along_axis(v,sort,axis=1);q=np.take_along_axis(q,sort,axis=1)
  idx=np.argsort(v[:,0]*len(li)+v[:,1]);v=v[idx];q=q[idx]
  return np.flatnonzero(((v[1:]==v[:-1]).all(1))&((q[1:]!=q[:-1]).any(1)))
 field=np.empty((len(m.loops),3),'f')
 mv.attributes['KS541_Grain'].data.foreach_get('vector',field.ravel())
 old=np.load(ROOT541/'Tools'/f'static{k}.npz')['orig_attribute']
 diff=np.setxor1d(seams(old),seams(field))
 data[k]={'seam_count_diff':len(diff)}
 assert not len(diff)
 if k in ('0938','0939'):
  N=m.materials[0].node_tree.nodes
  z=N['亚像素抑制'].inputs[0].links[0].from_node
  assert z.operation=='MULTIPLY'and z.inputs[1].links[0].from_node.attribute_name=='KS541_Footprint'
  a=np.empty(len(m.loops),'f');mv.attributes['KS541_Footprint'].data.foreach_get('value',a)
  assert np.array_equal(a,np.load(ROOT541/'Tools'/f'foot{k}.npy'))
  data[k].update(footprint_min=float(a.min()),corner_count=len(a),attenuated=int(sum(a<1)),shader_connected=True)
print(data)
(ROOT541/'Audit/cloth541footprint.json').write_text(json.dumps(data,indent=1),'utf8')

