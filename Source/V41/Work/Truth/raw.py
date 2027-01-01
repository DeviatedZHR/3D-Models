"""Read the original FBX polygon and normal buffers before Blender import triangulation/validation."""
from pathlib import Path
from io_scene_fbx.parse_fbx import parse
import numpy as np, json
p=Path(__file__).resolve().parent;u=p.parents[1]/'Project/Assets/Keystone/Source'
def child(root,key):return next(s for s in root.elems if s.id==key)
def data(root,key):return child(root,key).props[0]
def inspect(f):
 root,ver=parse(str(u/f))
 meshes=[x for x in child(root,b'Objects').elems if x.id==b'Geometry' and x.props[2]==b'Mesh']
 hair,=[x for x in meshes if len(data(x,b'Vertices'))==15610*3]
 idx=np.array(data(hair,b'PolygonVertexIndex'),dtype='i');p0=idx.copy();p0[p0<0]=~p0[p0<0]
 polys=np.split(p0,np.where(idx<0)[0]+1)[:-1];find=[2164,2219,2220]
 duplicate=[j for j,face in enumerate(polys)if sorted(map(int,face))==find]
 norm=child(hair,b'LayerElementNormal')
 direct=data(norm,b'ReferenceInformationType').decode()
 V=np.array(data(norm,b'Normals')).reshape(-1,3)
 if direct=='IndexToDirect':V=V[np.array(data(norm,b'NormalsIndex'))]
 mapping=data(norm,b'MappingInformationType').decode()
 print(f,len(V),mapping,direct,len(idx),len(polys),duplicate,flush=True)
 if mapping in ('ByVertice','ByVertex','ByControlPoint'):V=V[p0]
 assert len(V)==len(idx)
 invalid=np.where(np.linalg.norm(V,axis=1)<1e-8)[0]
 return dict(version=ver,meshes=len(meshes),hair_name=hair.props[1].decode(),corners=len(p0),rawFaceIndices=duplicate,normalCount=len(V),zeroCornerIndex=invalid.tolist(),zeroVertex=p0[invalid].tolist(),mapping=mapping,method=direct)
summary={f:inspect(f)for f in ('Full.fbx','Keystone.fbx')}
print(summary)
(p/'raw.json').write_text(json.dumps(summary,indent=2),'utf-8')
