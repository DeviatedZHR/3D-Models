"""Geometry-only, one morph per sample for side-by-side shoulder review in Blender."""
from pathlib import Path
import numpy as np, json,struct,hashlib
R=Path(__file__).resolve().parents[1]
U=R/'Temp'
file=R/'Blender/V53.3-Shoulder-F001-170.glb'
parts=['0972']
doc=dict(asset=dict(version='2.0',generator='V53.3 garment review'),scene=0,scenes=[dict(nodes=[0,1])],nodes=[],meshes=[],accessors=[],buffers=[],bufferViews=[],materials=[],animations=[])
data=bytearray()
def add(a,idx=False,vertex=False):
 a=np.ascontiguousarray(a,dtype='<u4' if idx else '<f4');n=a.shape[0]
 view=dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes)
 if vertex:view['target']=34962
 if idx:view['target']=34963
 ac=dict(bufferView=len(doc['bufferViews']),componentType=5125 if idx else 5126,count=n,type='SCALAR' if a.ndim==1 else 'VEC3',min=a.reshape(n,-1).min(0).tolist(),max=a.reshape(n,-1).max(0).tolist())
 doc['bufferViews'].append(view);doc['accessors'].append(ac);data.extend(a.tobytes());return len(doc['accessors'])-1
n=170;times=add(np.arange(1,n+1)/24.);weights=add(np.eye(n,dtype='f')[:,1:].reshape(-1))
anim=dict(name='V53.3  Motion',channels=[],samplers=[dict(input=times,output=weights,interpolation='LINEAR')]);doc['animations'].append(anim)
for j,k in enumerate(['S0','S1']):
 d=dict(np.load(U/(k+'.npz')));lab=d['ids'][d['part']];v=np.load(U/('film'+k+'.npy'),mmap_mode='r')
 f=np.load(U/('tris'+k+'.npy'),mmap_mode='r')[1];f=f[np.isin(lab[f[:,0]],parts)]
 f=f[(v[1,f,2].min(axis=1)>1130)&(abs(v[1,f,0]).max(axis=1)<223)]
 ids,ix=np.unique(f.ravel(),return_inverse=True)
 pos=np.asarray(v[1:,ids][:,:,[0,2,1]],'f')*np.array([.001,.001,-.001],'f')
 mname='V53.3 Shoulder • '+k
 doc['materials'].append(dict(name=mname,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[[.495,.57,.668,1],[.375,.618,.604,1]][j],roughnessFactor=.72,metallicFactor=0)))
 prim=dict(indices=add(ix.ravel(),True),material=j,attributes=dict(POSITION=add(pos[0],vertex=True)),targets=[dict(POSITION=add(p-pos[0],vertex=True))for p in pos[1:]])
 doc['meshes'].append(dict(name=mname,primitives=[prim],weights=[0.]*(n-1),extras=dict(targetNames=['F%03d'%i for i in range(2,n+1)])))
 doc['nodes'].append(dict(name=mname,mesh=j,translation=[(j-.5)*.70,0,0]))
 anim['channels'].append(dict(sampler=0,target=dict(node=j,path='weights')))
 np.savez(U/('mcpShoulder'+k+'.npz'),ids=ids)
doc['buffers'].append(dict(byteLength=len(data)))
js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*((-len(js))%4)
file.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(data),len(js),0x4e4f534a)+js+struct.pack('<II',len(data),0x004e4942)+data)
print(file.stat().st_size,hashlib.sha256(file.read_bytes()).hexdigest())
