"""Export reconstructed meshes, original-compatible joint IDs and additive pose-space packets.
KFB7 = lossless triangle mesh. KFD7 = sparse post-skin world offsets in 10 um units.
All frame packets carry 128 bits of the geometry digest to catch stale index layouts.
"""
from pathlib import Path
import numpy as np, gzip, hashlib, json, struct, sys
from scipy.spatial import cKDTree
here=Path(__file__).resolve().parent;root=here.parent
src=root/'Anatomy';assets=root/'Site/assets'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,data):
    p.parent.mkdir(exist_ok=True,parents=True)
    if not p.is_file() or p.read_bytes()!=data:p.write_bytes(data)
def gz(raw):return gzip.compress(raw,5,mtime=0)
def collar(x):
    # Transfer only the baked ambient scalar for coincident 0559 positions.
    # New body vertices require no reference to any old Fit row, indices or normals.
    m=json.loads((assets/'model.json').read_bytes())
    a,n=m['objs']['Game_0559']
    glb=gzip.decompress((assets/'character.glb.gz').read_bytes())
    size=int.from_bytes(glb[12:16],'little')
    doc=json.loads(glb[20:20+size])
    v=doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes']['POSITION']]
    buf=doc['bufferViews'][v['bufferView']]
    p=28+size+buf.get('byteOffset',0)+v.get('byteOffset',0)
    y=np.ndarray((n,3),'<f4',buffer=glb,offset=p+a*36,strides=(36,4))
    surface=gzip.decompress((assets/'surface.gz').read_bytes())
    ao=np.frombuffer(surface,'u1',4*n,4*a).reshape(n,4)[:,3]
    dist,idx=cKDTree(y).query(x,k=3)
    weights=1./np.maximum(dist,1.e-6)**2
    scalar=(ao[idx]*weights).sum(axis=1)/weights.sum(axis=1)
    return np.rint(scalar*np.clip((.036-dist[:,0])/.026,0,1)).astype('u1')
def pack_mesh():
    payload=[];meshes={}
    for key in ('body','shorts'):
        file=src/(key+'.npz')
        with np.load(file,allow_pickle=False) as a:
            pos=a['pos'].astype('<f4');n=len(pos)
            faces=a['faces'].astype('<u4');t=len(faces)
            ids=a['ids'].astype('u1');weights=a['weights'].astype('<f4')
            assert n and t and pos.shape==(n,3) and faces.shape==(t,3) and ids.shape==weights.shape==(n,4)
            assert np.isfinite(pos).all() and faces.max()<n
            assert (a['ids']>=0).all() and a['ids'].max()<156 and weights.min()>=0
            error=float(abs(weights.sum(axis=1)-1).max())
            assert error<1.e-5
            zone=a['region'].astype('u1').reshape(-1) if key=='body' else np.full(n,16,'u1')
            assert len(zone)==n and 0<zone.min()<=zone.max()<=16
            ao=collar(pos) if key=='body' else np.zeros(n,'u1')
            base=np.broadcast_to([255,226,220] if key=='body' else [32,40,84],(n,3))
            color=a.get('color',base/255.)
            if color.ndim==1:color=np.broadcast_to(color,(n,3))
            assert color.shape==(n,3) and np.min(color)>=0 and np.max(color)<=1
            colors=np.rint(color*255).astype('u1')
            padded=np.zeros((n,8),'u1');padded[:,:3]=colors;padded[:,3]=ao;padded[:,4]=zone
            meshes[key]=dict(vertices=n,triangles=t,weightError=error,regionCounts=np.bincount(zone).tolist(),jointList=np.unique(ids[weights>0]).tolist(),aoVertices=int(np.count_nonzero(ao)),source_sha256=sha(file.read_bytes()))
            # Four-byte record per triangle for the true editable edge overlay.
            # Weight zero marks a tessellation diagonal, never an edit-mode edge.
            original=set()
            for f in np.concatenate([a['tri'][:,[0,1]],a['tri'][:,[1,2]],a['tri'][:,[2,0]]]+[a['quad'][:,[k,(k+1)%4]]for k in range(4)]):
                original.add(tuple(sorted(f)))
            mask=np.array([[int(tuple(sorted((f[(i+1)%3],f[(i+2)%3])))in original)for i in range(3)]+[0]for f in faces],dtype='u1')
            assert int((mask[:,:3]==0).sum())==2*len(a['quad'])
            meshes[key].update(editableQuads=len(a['quad']),editableTriangles=len(a['tri']))
            payload.append(struct.pack('<2I',n,t)+b''.join(u.tobytes() for u in (pos,faces,ids,weights,padded,mask)))
    flat=b''.join(payload)
    digest=hashlib.sha256(flat).digest()[:16]
    raw=b'KFB7'+struct.pack('<I',156)+digest+flat
    compressed=gz(raw)
    save(assets/'anatomy.gz',compressed)
    report=dict(objects=meshes,layout=digest.hex(),rawBytes=len(raw),zipBytes=len(compressed),sha256=sha(compressed))
    print('KFB7',len(raw),len(compressed),report['layout'])
    return report
def packet(tag,data,report,frames,dest,start=0,stop=None):
    arrays=[];counts=[];maxErr=0.
    stop=frames if stop is None else stop
    for mesh in ['body','shorts']:
        n=report['objects'][mesh]['vertices']
        if mesh not in data:raise KeyError(tag+' '+mesh)
        src_index=data.get(mesh+'_idx',np.arange(n)).astype('<u4').reshape(-1)
        delta=data[mesh]
        assert delta.shape==(frames,len(src_index),3),(tag,mesh,delta.shape,frames,len(src_index))
        assert src_index.size==np.unique(src_index).size and (not src_index.size or src_index.max()<n)
        x=delta[start:stop]
        assert np.isfinite(x).all()
        q=np.rint(x*1.e5) if x.dtype.kind=='f' else x
        assert np.min(q,initial=0)>=-32768 and np.max(q,initial=0)<=32767
        maxErr=max(maxErr,float(np.max(np.abs(q/1.e5-x),initial=0))*1000 if x.dtype.kind=='f' else 0)
        use=np.any(q!=0,axis=(0,2))
        idx=src_index[use]
        counts.append(len(idx));arrays.append(idx.tobytes());arrays.append(q[:,use,:].astype('<i2').tobytes())
        if len(arrays[-1])%4:arrays.append(b'\0\0')
    raw=b'KFD7'+struct.pack('<3I',stop-start,*counts)+bytes.fromhex(report['layout'])+b''.join(arrays)
    compressed=gz(raw)
    save(dest,compressed)
    return dict(frames=stop-start,activeVertices=counts,rawBytes=len(raw),zipBytes=len(compressed),maxAxisError_mm=maxErr,sha256=sha(compressed))
def clip(tag,n,report,dest):
    file=src/'Delta'/(tag+'.npz')
    with np.load(file,allow_pickle=False)as data:
        r=packet(tag,data,report,n,dest)
        if tag=='legacy':report['interactive']=packet(tag,data,report,n,assets/'interactive-body.gz',18,183)
    r['input_sha256']=sha(file.read_bytes())
    print(tag,n,r['activeVertices'],r['zipBytes'])
    return r
if __name__=='__main__':
    d=pack_mesh()
    d['legacy']=clip('legacy',673,d,assets/'legacy-body.gz')
    save(here/'mesh47.json',json.dumps(d,indent=1).encode())

