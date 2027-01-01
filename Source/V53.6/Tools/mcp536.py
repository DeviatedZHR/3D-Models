"""Write three static Blender/MCP inspection GLBs from the evaluated comparison meshes.

Run with Python + NumPy + SciPy. Never connects to Blender. Source coordinate
arrays are in mm. glTF uses metres, +Y up, +Z facing the viewer.
"""
from pathlib import Path
import sys, os, json, struct, hashlib
sys.dont_write_bytecode=True
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
TEMP=ROOT/'Temp'
sys.path.insert(0,str(ROOT/'Tools'))
sys.path.insert(1,str(ROOT.parent/'V53.3'/'Tools'))
from ctx536 import *
w=np.load(U6/'film.npy',mmap_mode='r')
from poses533 import xyz,style,head_groups,iris,normals,linear,pad
CASES={name+'536':(f,[('T1',-d),('U1',d)]) for name,f,d in [('try',171,.48),('gray',0,.56),('up',37,.48),('walk',140,.46),('side',171,.42),('seat',160,.49)]}
GRAY=('Clay / body','CCD1DB',0.,.79)
SHORTS=('Clay / shorts','AAB2C0',0.,.76)
HAIR=('Clay / hair','BEC5D2',0.,.75)
def swatch(label,gray,version):
    if gray:
        if label=='0973':return SHORTS
        if label in ('0538','0539'):return HAIR
        return GRAY
    if label=='0973' and version in ['T1','U1']:return ('Mist blue shorts','C0C8DA',0.,.76)
    return style(label)

def selections(version,frame,proto,base,cut):
    gray=frame==0
    if version=='V53.4':
        # The reference shell is kept exactly as supplied. No head or shorts.
        return k.q,{GRAY:[k.T]}
    t1=version in ['T1','U1']
    v=proto['v'] if t1 else k.original(frame)
    assert v.shape==k.v.shape and np.isfinite(v).all()
    if frame==37:
        triangles=np.load(k.H/'Temp/trisS1.npy',mmap_mode='r')[frame].astype('i')
    else:triangles=k.F
    assert np.all(k.lab[triangles[:,0]]==k.lab[triangles[:,1]]) and np.all(k.lab[triangles[:,0]]==k.lab[triangles[:,2]])
    allowed=set(k.head.split()+['0972','0973'])
    labels=k.lab[triangles[:,0]]
    groups={}
    hidden=k.s['hidden']
    for j,name in enumerate(k.ids):
        if hidden[j] or name=='0012':continue
        if gray and name not in allowed:continue
        if t1 and name in ('0972','0973'):continue
        sub=triangles[labels==name]
        if not len(sub):continue
        if name=='0010' and not gray:
            head_groups(base,sub,groups)
        else:
            groups.setdefault(swatch(name,gray,version),[]).append(sub)
    if t1:
        p=proto['p'];u=proto['u']
        uf=np.load(k.U/'shorts.npz')['f']
        assert p.shape==k.q.shape and uf.max()<len(u)
        # Remove the shoe-interior skin only for T1 wear previews. Mask by
        # original F000 coordinates so frame changes cannot shift the crop.
        groups.setdefault(swatch('0972',gray,version),[]).append((k.T if gray else k.T[~cut])+len(v))
        groups.setdefault(swatch('0973',gray,version),[]).append(uf+len(v)+len(p))
        v=np.concatenate((v,p,u))
    return v,groups

def validate(blob,count):
    sig,version,length,n,kind=struct.unpack_from('<4sIIII',blob)
    assert sig==b'glTF' and version==2 and len(blob)==length and kind==0x4e4f534a
    doc=json.loads(blob[20:20+n]);blen,bt=struct.unpack_from('<II',blob,n+20)
    assert bt==0x004e4942 and blen==len(blob)-28-n and doc['buffers'][0]['byteLength']==blen
    def get(index):
        a=doc['accessors'][index];view=doc['bufferViews'][a['bufferView']]
        width=1 if a['type']=='SCALAR' else 3
        assert view['byteLength']==a['count']*width*4 and view['byteOffset']%4==0
        assert view['byteOffset']+view['byteLength']<=blen
        return np.frombuffer(blob,dtype='<u4' if width==1 else '<f4',offset=n+28+view['byteOffset'],count=a['count']*width).reshape(-1,width)
    assert len(doc['nodes'])==len(count)
    for i,mesh in enumerate(doc['meshes']):
        total=0
        for prim in mesh['primitives']:
            attr=prim['attributes'];P=get(attr['POSITION']);N=get(attr['NORMAL']);f=get(prim['indices'])
            assert len(f)%3==0 and f.max()<len(P) and len(N)==len(P)
            assert np.isfinite(P).all() and np.allclose(np.linalg.norm(N,axis=1),1.,atol=1.e-5)
            if 'COLOR_0'in attr:
                rgb=get(attr['COLOR_0']);assert rgb.shape==P.shape and np.isfinite(rgb).all()
            total+=len(f)//3
        assert total==count[i]

def write(key):
    frame,cases=CASES[key]

    base=np.load(k.H/'Temp/naturalS1.npz')['v'][0].astype('d')
    cut=k.body()[k.T,2].min(1)<105.
    doc=dict(asset=dict(version='2.0',generator='Keystone V53.6 | Static preview'),
             scene=0,scenes=[dict(name=key,nodes=[])],nodes=[],meshes=[],
             materials=[],accessors=[],bufferViews=[],buffers=[])
    raw=bytearray();materials={};info=[];counts=[]
    def add(a,index=False,bounds=False):
        a=np.ascontiguousarray(a,dtype='<u4' if index else '<f4')
        view=dict(buffer=0,byteOffset=len(raw),byteLength=a.nbytes,target=34963 if index else 34962)
        raw.extend(pad(a.tobytes()))
        ac=dict(bufferView=len(doc['bufferViews']),componentType=5125 if index else 5126,count=len(a),type='SCALAR' if index else 'VEC3')
        if bounds:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        doc['bufferViews'].append(view);doc['accessors'].append(ac)
        return len(doc['accessors'])-1
    for iz,(variant,dx) in enumerate(cases):
        Z=(old if variant=='T1' else w)[frame];proto=dict(v=Z[:pc],p=Z[pc:scut],u=Z[scut:])
        v,groups=selections(variant,frame,proto,base,cut)
        name=f'V536_{variant}_F{frame:03d}'
        prims=[];verts=[];nt=0
        for data,faces in groups.items():
            label,color,metal,rough=data
            if data not in materials:
                materials[data]=len(doc['materials'])
                mat=dict(baseColorFactor=linear(color).tolist()+[1.],metallicFactor=metal,roughnessFactor=rough)
                doc['materials'].append(dict(name='V536 '+label,doubleSided=True,pbrMetallicRoughness=mat))
            tri=np.concatenate(faces)
            indices,flat=np.unique(tri.ravel(),return_inverse=True)
            pts=v[indices];flat=flat.reshape(-1,3);verts.append(pts)
            attrs=dict(POSITION=add(xyz(pts)*.001,bounds=True),NORMAL=add(xyz(normals(pts,flat))))
            if label=='Iris':attrs['COLOR_0']=add(iris(base[indices]))
            prims.append(dict(attributes=attrs,indices=add(flat.ravel(),index=True),material=materials[data],mode=4))
            nt+=len(tri)
        doc['scenes'][0]['nodes'].append(iz)
        doc['nodes'].append(dict(name=name,mesh=iz,translation=[dx,0.,0.]))
        doc['meshes'].append(dict(name=name,primitives=prims))
        full=np.concatenate(verts)*.001+[dx,0.,0.]
        info.append(dict(name=name,offset_x_m=dx,triangles=nt,masked_foot_faces=int(cut.sum())if frame and variant in ['T1','U1'] else 0,
                         blender_bounds_m=np.array([full.min(0),full.max(0)]).round(4).tolist()))
        counts.append(nt)
    doc['buffers'].append(dict(byteLength=len(raw)))
    text=pad(json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode('utf-8'),b' ')
    out=struct.pack('<4sIIII',b'glTF',2,28+len(text)+len(raw),len(text),0x4e4f534a)+text+struct.pack('<II',len(raw),0x004e4942)+raw
    validate(out,counts)
    dest=ROOT/'Mapping'/(key+'.glb')
    dest.write_bytes(out)
    assert dest.read_bytes()==out
    print(json.dumps(dict(path=str(dest),nodes=info,sha256=hashlib.sha256(out).hexdigest()),ensure_ascii=False),flush=True)
if __name__=='__main__':
    for key in (sys.argv[1:] or CASES):
        if key!='side536':write(key)
