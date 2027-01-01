"""Sixteen static world-space comparison GLBs for Blender/MCP. No live connection.

Run python -B Tools/gl541.py
--check builds and validates in memory without writing preview files.
Coordinates supplied in Blender mm. GLB coordinates are Y-up metres.
"""
from pathlib import Path
import argparse,sys,os,json,struct,hashlib,math
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
TEMP=ROOT/'Temp'
sys.path[:0]=[str(ROOT.parent/t/'Tools')for t in ('V53.5','V53.3')]
import kit535 as k
from poses533 import xyz,style,head_groups,iris,normals,linear,pad
V=('A1','B1')
K=V
CASES={k:(f,K,a)for k,f,a in [('yoke16',171,0),('yokeback16',171,180),('waistback16',171,180),('stand16',171,90),('squat16',150,55),('rise16',165,123),('contact16',157,100),('sitting16',160,90),('back16',144,145),('gray16',160,90),('front16',171,0),('inner16',171,90),('oblique16',171,52),('upper16',37,96),('cross16',130,75),('rear16',160,138),('leaving16',163,151),('lift16',37,36),('hug16',130,30),('edge541',37,148),('detail541',171,87),('top541',171,39),('final541',171,0)]}
GRAY=('Clay / body','CCD1DB',0.,.79)
SHORTS=('Clay / shorts','AAB2C0',0.,.76)
HAIR=('Clay / hair','BEC5D2',0.,.75)
WORN_SHORTS=('Mist blue shorts','C0C8DA',0.,.76)
PC=len(k.v);SC=PC+len(k.q)
with np.load(k.U/'shorts.npz')as z:
    UF=z['f'].astype('i')
    NV=SC+len(z['p'])
BASE=np.load(k.H/'Temp/naturalS1.npz')['v'][0].astype('d')
CUT=k.body()[k.T,2].min(1)<=105.
def swatch(label,gray):
    if label=='0973':return SHORTS if gray else WORN_SHORTS
    if not gray:return style(label)
    if label in ('0538','0539'):return HAIR
    return GRAY
def selections(source,frame):
    gray=focus=='gray16';inneronly=focus in ('edge541','yoke16','yokeback16','inner16','upper16','oblique16','cross16')
    TEMP=ROOT/'Temp'
    filename=ROOT.parent/'V53.6/Temp/film.npy' if source=='V0' else TEMP/(source+'.npy')
    w=np.load(filename,mmap_mode='r')
    assert w.shape==(172,NV,3),w.shape
    v=np.array(w[frame],dtype='d')
    assert np.isfinite(v).all()
    if 0<frame<171:
        triangles=np.load(k.H/'Temp/trisS1.npy',mmap_mode='r')[frame].astype('i')
    else:triangles=k.F
    assert np.all(k.lab[triangles[:,0]]==k.lab[triangles[:,1]]) and np.all(k.lab[triangles[:,0]]==k.lab[triangles[:,2]])
    allowed=set(k.head.split())
    labels=k.lab[triangles[:,0]]
    groups={}
    hidden=k.s['hidden']
    coat_faces=coat_vertices=dress_faces=dress_vertices=0
    for j,name in enumerate(k.ids):
        if hidden[j] or name in ('0012','0972','0973'):continue
        if gray and name not in allowed:continue
        if inneronly and name not in allowed and name not in ('Dress','0959','0960','0961','0962','0963','0964','0965','0966'):continue
        if (name=='Dress' or (name in ('0941','0942','0943')and source=='B1')) and source in V:
            # The legacy placeholder in the common film must never show through the new garment.
            with np.load(TEMP/(source+'_'+('dress' if name=='Dress' else name)+'.npz')) as data:
                p=data['p'][frame].astype('d')
                f=data['f'].astype('i')
                if f.ndim==3:f=f[frame]
            f=f[np.any(f,axis=1)]
            assert p.ndim==2 and p.shape[1]==3 and np.isfinite(p).all()
            assert f.ndim==2 and f.shape[1]==3 and 0<=f.min()<=f.max()<len(p)
            sub=f+len(v)
            v=np.vstack((v,p))
            if name=='Dress':dress_faces,dress_vertices=len(f),len(p)
        elif name=='0940' and source in V:
            # The first 2530 points of the recut are in the shared film array
            # only for compatibility. Never draw that legacy partial shell.
            path=TEMP/(source+'_coat.npz')
            if not path.is_file():raise FileNotFoundError(f'Missing evaluated 0940: {path}')
            with np.load(path) as data:
                p=data['p'][frame].astype('d')
                f=data['f'][frame].astype('i')
            f=f[np.any(f,axis=1)]
            assert p.ndim==2 and p.shape[1]==3 and np.isfinite(p).all()
            assert f.ndim==2 and f.shape[1]==3 and 0<=f.min()<=f.max()<len(p)
            sub=f+len(v)
            v=np.vstack((v,p))
            coat_faces,coat_vertices=len(f),len(p)
        else:
            sub=triangles[labels==name]
            if name=='Dress':dress_faces,dress_vertices=len(sub),int(np.sum(k.lab==name))
            if name=='0940':coat_faces,coat_vertices=len(sub),int(np.sum(k.lab==name))
        if not len(sub):continue
        if name=='0010' and not gray:head_groups(BASE,sub,groups)
        else:groups.setdefault(swatch(name,gray),[]).append(sub)
    if source in V and not gray :
        with np.load(TEMP/(source+'_extra.npz')) as extra:
            ef=extra['f'][frame];ef=ef[np.any(ef,axis=1)]
            mask=ef.min(1)>=int(extra['waist_start']) if 'waist_start'in extra and int(extra['waist_count']) else np.zeros(len(ef),bool)
            inner=(ef.min(1)>=int(extra['binding_start']))&(~mask) if 'binding_start'in extra and int(extra['binding_count']) else np.zeros(len(ef),bool)
            if not inneronly:groups.setdefault(swatch('0943',False),[]).append(ef[~(mask|inner)]+len(v))
            if inner.any():groups.setdefault(swatch('Dress',False),[]).append(ef[inner]+len(v))
            if mask.any():groups.setdefault(swatch('0973',False),[]).append(ef[mask]+len(v))
            v=np.vstack([v,extra['p'][frame]])
    assert len(UF)>0 and UF.min()>=0 and UF.max()<NV-SC
    groups.setdefault(swatch('0972',gray),[]).append((k.T if gray else k.T[~CUT])+PC)
    groups.setdefault(swatch('0973',gray),[]).append(UF+SC)
    assert bool(coat_faces)==(not gray and not inneronly)
    assert bool(dress_faces)==(not gray)
    return v,groups,dict(source=source,frame=frame,coat_vertices=coat_vertices,coat_faces=coat_faces,
                         dress_faces=dress_faces,dress_vertices=dress_vertices,inner_only=inneronly,
                         shorts_faces=len(UF),masked_foot_faces=0 if gray else int(CUT.sum()))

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
    for part in ('nodes','meshes','materials'):
        assert len(set(item['name'] for item in doc[part]))==len(doc[part])
    for i,mesh in enumerate(doc['meshes']):
        assert doc['nodes'][i]['mesh']==i
        assert doc['nodes'][i]['extras']['shorts_faces']==len(UF)
        assert np.isclose(np.linalg.norm(doc['nodes'][i]['rotation']),1.)
        total=0
        for prim in mesh['primitives']:
            attr=prim['attributes'];P=get(attr['POSITION']);N=get(attr['NORMAL']);f=get(prim['indices'])
            assert len(f)%3==0 and f.max()<len(P) and len(N)==len(P)
            assert np.isfinite(P).all() and np.allclose(np.linalg.norm(N,axis=1),1.,atol=1.e-5)
            if 'COLOR_0'in attr:
                rgb=get(attr['COLOR_0']);assert rgb.shape==P.shape and np.isfinite(rgb).all()
            total+=len(f)//3
        assert total==count[i]

def build(key):
    global focus
    focus=key
    frame,cases,angle=CASES[key]
    angle=-angle
    theta=math.radians(angle)
    yaw=[0.,math.sin(theta*.5),0.,math.cos(theta*.5)]
    c,sn=math.cos(theta),math.sin(theta)
    rotation=np.array([[c,-sn,0],[sn,c,0],[0,0,1]])
    doc=dict(asset=dict(version='2.0',generator='Keystone V54.1 | Static preview'),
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
    bounds=[]
    for iz,variant in enumerate(cases):
        source='V2' if variant=='K0' else variant
        v,groups,meta=selections(source,frame)
        name=f'V541_{key}_{variant}_F{frame:03d}'
        meta.update(variant=variant,yaw_deg=angle)
        prims=[];verts=[];nt=0
        for data,faces in groups.items():
            label,color,metal,rough=data
            if data not in materials:
                materials[data]=len(doc['materials'])
                mat=dict(baseColorFactor=linear(color).tolist()+[1.],metallicFactor=metal,roughnessFactor=rough)
                doc['materials'].append(dict(name=f'V541_{key}_'+label,doubleSided=True,pbrMetallicRoughness=mat))
            tri=np.concatenate(faces)
            indices,flat=np.unique(tri.ravel(),return_inverse=True)
            pts=v[indices];flat=flat.reshape(-1,3);verts.append(pts)
            attrs=dict(POSITION=add(xyz(pts)*.001,bounds=True),NORMAL=add(xyz(normals(pts,flat))))
            if label=='Iris':attrs['COLOR_0']=add(iris(BASE[indices]))
            prims.append(dict(attributes=attrs,indices=add(flat.ravel(),index=True),material=materials[data],mode=4))
            nt+=len(tri)
        doc['scenes'][0]['nodes'].append(iz)
        doc['nodes'].append(dict(name=name,mesh=iz,rotation=yaw,extras=meta))
        doc['meshes'].append(dict(name=name+'_Mesh',primitives=prims))
        full=(np.concatenate(verts)@rotation.T)*.001
        bounds.append(np.array([full.min(0),full.max(0)]))
        counts.append(nt)
    # Equal pitch around the world origin, with at least 15 cm clear between
    # actual posed bounds. Include hair, feathers, raised arms and yaw.
    clearance=.15
    pitch=max(.88,max((a[1,0]-b[0,0]+clearance for a,b in zip(bounds,bounds[1:])),default=.88))
    pitch=math.ceil(pitch*100)/100
    for i,(node,bb,nt) in enumerate(zip(doc['nodes'],bounds,counts)):
        dx=round((i-(len(cases)-1)*.5)*pitch,5)
        node['translation']=[dx,0.,0.]
        bb[:,0]+=dx
        if i:assert bb[0,0]-bounds[i-1][1,0]>=clearance-1e-7
        info.append(dict(name=node['name'],offset_x_m=dx,triangles=nt,
                         blender_bounds_m=bb.round(4).tolist(),**node['extras']))
    doc['buffers'].append(dict(byteLength=len(raw)))
    text=pad(json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode('utf-8'),b' ')
    out=struct.pack('<4sIIII',b'glTF',2,28+len(text)+len(raw),len(text),0x4e4f534a)+text+struct.pack('<II',len(raw),0x004e4942)+raw
    validate(out,counts)
    return out,info

def write(key,check=False):
    out,info=build(key)
    dest=ROOT/'Mapping'/(key+'.glb')
    if not check:
        dest.parent.mkdir(exist_ok=True)
        dest.write_bytes(out)
        assert dest.read_bytes()==out
    print(json.dumps(dict(path=str(dest),saved=not check,nodes=info,sha256=hashlib.sha256(out).hexdigest()),ensure_ascii=False),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('keys',nargs='*')
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    keys=[key.removesuffix('.glb') for key in args.keys] or list(CASES)
    if not set(keys)<=set(CASES):ap.error('Choose from '+', '.join(CASES))
    for key in keys:write(key,args.check)
