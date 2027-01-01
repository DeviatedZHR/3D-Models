"""Export the four independently evaluated F037+F130 wear meshes as a glTF 2.0 static comparison.
No Blender dependency. Model axes in source are X right, -Y towards viewer, Z up, in mm.
"""
import json,struct,hashlib,os,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/'Temp'
VARIANTS=['F037_R0','F037_R1','F130_R0','F130_R1']
def linear(c):
    a=np.array(list(bytes.fromhex(c)),dtype=float)/255
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def style(k):
    # Approximate viewport swatches only. Distinct from character shaders in the master.
    if k in ('0972','0010','0012','0009'):return 'Skin','F5D5CE',0.,.72
    if k in ('0538','0539'):return 'Silver hair','E1DDE6',.05,.48
    if k in ('0422','0423'):return 'Lashes','55486B',.03,.33
    if k in ('0935','0936','0948','0949','Dress'):return 'Porcelain','F5F1F6',.01,.58
    if k in ('0950',):return 'Sky','B6C9F0',.01,.48
    if k in ('0001','0004','0008','0937'):return 'Satin','263D83',.05,.35
    if k in ('0938','0939','0940','0941','0942','0943','0974'):return 'Cobalt','203775',.025,.53
    if k in ('Cascade','Middle','Turn','0973'):return 'Pleat','2B2740',.04,.5
    if k in ('0959','0960'):return 'Socks','D7DBEF',0.,.72
    if k in ('0961','0962','0963','0964'):return 'Leather','242538',.06,.36
    if k in ('Seat','Pin'):return 'Ring','655E66',.57,.4
    if k in ('0000',):return 'Embroidery','DEE5F8',.08,.42
    if k.isdigit() and 10<int(k)<422:return 'Eyelid','514368',.02,.53
    if k.isdigit() and 423<int(k)<538:return 'Eye white','FDF9FF',0.,.36
    if k.isdigit() and 612<=int(k)<=843 and int(k) not in (727,728):return 'Feathers','C2CEF5',.1,.37
    return 'Silver','A79EA2',.6,.34
def head_groups(v,sel,groups):
    # The baked head includes separate islands for eyes and mouth. No UV data in these files.
    from scipy.sparse.csgraph import connected_components
    from scipy.sparse import coo_matrix
    ix,fi=np.unique(sel.ravel(),return_inverse=True);fi=fi.reshape(-1,3)
    _,co=connected_components(coo_matrix((np.ones(fi.size),(fi.ravel(),fi[:,[1,2,0]].ravel())),shape=(len(ix),len(ix))),directed=False)
    ci=co[fi[:,0]]
    for j in np.unique(ci):
        q=v[ix[co==j]];x,y,z=q.mean(0);w,d,h=np.ptp(q,axis=0)
        styleid=style('0010')
        if 27<abs(x)<51 and y<-35 and 1506<z<1528 and h>18:
            if w>32:styleid=('Eye white','FCF8FD',0.,.42)
            else:styleid=('Iris','FFFFFF',0.,.38)
        elif 27<abs(x)<51 and y<-35 and 1506<z<1528 and w<9:
            styleid=('Sparkle','FFFFFF',0.,.28)
        elif 33<abs(x)<60 and y<-52 and h<12 and z>1520:
            styleid=('Brow','958096',0.,.6)
        elif abs(x)<16 and y<-73 and 1463<z<1473 and h<4:
            styleid=('Lip','9D666F',0.,.57)
        groups.setdefault(styleid,[]).append(sel[ci==j])
def iris(pts):
    color=np.ones_like(pts)
    for mask in (pts[:,0]<0,pts[:,0]>=0):
        q=pts[mask];u=(q[:,[0,2]]-q[:,[0,2]].min(0))/np.ptp(q[:,[0,2]],axis=0)*2-1
        x,y=u.T;rad=np.hypot(x,y)
        a=linear('464783');b=linear('AEC4FF');c=linear('3D366F')
        value=b+np.clip(.48+y*.78,0,1)[:,None]*(a-b)
        value+=np.clip(np.maximum((rad-.78)*6,(.39-rad)*7),0,1)[:,None]*(c-value)
        value+=np.clip(1.6-6*np.hypot(x+.36,y-.38),0,1)[:,None]*(1.-value)
        color[mask]=value
    return color.astype('<f4')
def normals(p,f):
    tris=p[f].astype('d')
    n=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-18)
    out=np.zeros_like(p,dtype='d')
    for i in range(3):
        a=tris[:,(i+1)%3]-tris[:,i]
        b=tris[:,(i+2)%3]-tris[:,i]
        w=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),(a*b).sum(axis=1))
        for c in range(3):out[:,c]+=np.bincount(f[:,i],weights=n[:,c]*w,minlength=len(p))
    L=np.linalg.norm(out,axis=1)
    out[L<1.e-10]=[0.,1.,0.]
    return out/np.linalg.norm(out,axis=1,keepdims=True)
def xyz(x):
    p=np.array(x[:,[0,2,1]],dtype='<f4');p[:,2]*=-1
    return p
def read(key):
    k=key[-2:];pose=int(key[1:4])
    vfile=TMP/(k+'.npz');nfile=TMP/('natural'+k+'.npz')
    with np.load(vfile)as a:
        names=a['ids'].tolist()
        f=a['f'].astype(np.int32)
        ids=a['part']
        mask=np.asarray(a['hidden'],bool)if 'hidden'in a else np.zeros(len(names),bool)
    v=np.load(TMP/('film'+k+'.npy'),mmap_mode='r')[pose].astype('d')
    f=np.load(TMP/('tris'+k+'.npy'),mmap_mode='r')[pose].astype(np.int32)
    if k in ('R0','R1'):
        with np.load(TMP/('sewn'+k+'.npz'))as a:
            t=a['v'][pose];f=np.concatenate([f,a['f']+len(v)]);v=np.concatenate([v,t])
            ids=np.r_[ids,np.full(len(t),names.index('Dress'),dtype=ids.dtype)]
    assert len(v)==len(ids) and np.isfinite(v).all()
    assert f.max()<len(v) and f.min()>=0 and np.all(ids[f[:,0]]==ids[f[:,1]]) and np.all(ids[f[:,0]]==ids[f[:,2]])
    assert 1350<v[:,2].max()<1950
    return v,f,ids,names,mask
def pad(b,token=b'\0'):return b+token*((-len(b))%4)
def save():
    doc=dict(asset=dict(version='2.0',generator='Keystone V53.2 F037+F130'),scene=0,scenes=[dict(name='V53.2',nodes=[])],
             nodes=[],meshes=[],materials=[],accessors=[],buffers=[],bufferViews=[])
    binary=bytearray()
    def add(data,kind,bound=False):
        data=np.ascontiguousarray(data)
        bv=dict(buffer=0,byteOffset=len(binary),byteLength=data.nbytes,target=34963 if kind=='SCALAR' else 34962)
        binary.extend(pad(data.tobytes()))
        ac=dict(bufferView=len(doc['bufferViews']),componentType=5125 if kind=='SCALAR' else 5126,count=len(data),type=kind)
        if bound:ac.update(min=data.min(axis=0).tolist(),max=data.max(axis=0).tolist())
        doc['bufferViews'].append(bv);doc['accessors'].append(ac)
        return len(doc['accessors'])-1
    info={};mats={}
    for i,k in enumerate(VARIANTS):
        v,f,ids,names,mask=read(k);groups={}
        base=np.load(TMP/('natural'+k[-2:]+'.npz'))['v'][0].astype('d')
        for pi,s in enumerate(names):
            if mask[pi] or s=='0012':continue
            sel=f[ids[f[:,0]]==pi]
            if len(sel)==0:continue
            if s=='0010':head_groups(base,sel,groups)
            else:groups.setdefault(style(s),[]).append(sel)
        prims=[];count=0
        for data,faces in groups.items():
            name,rgb,m,r=data
            if data not in mats:
                mats[data]=len(doc['materials'])
                doc['materials'].append(dict(name='V53.2 '+name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=linear(rgb).tolist()+[1.],metallicFactor=m,roughnessFactor=r)))
            sub=np.concatenate(faces)
            verts,indices=np.unique(sub.ravel(),return_inverse=True)
            pts=v[verts];indices=indices.reshape(-1,3)
            nor=normals(pts,indices)
            attrs=dict(POSITION=add(xyz(pts)*.001,'VEC3',True),NORMAL=add(xyz(nor),'VEC3'))
            if name=='Iris':attrs['COLOR_0']=add(iris(base[verts]),'VEC3')
            prims.append(dict(attributes=attrs,material=mats[data],mode=4,indices=add(indices.astype('<u4').ravel(),'SCALAR')))
            count+=len(indices)
        assert len(prims)>4
        n='V53.2_'+k
        doc['scenes'][0]['nodes'].append(i)
        dx=round((i-1.5)*.93,4)
        doc['nodes'].append(dict(name=n,mesh=i,translation=[dx,0.,0.]))
        doc['meshes'].append(dict(name=n,primitives=prims))
        info[k]=dict(offset_m=dx,triangles=count,hidden=[s for j,s in enumerate(names)if mask[j]],groups=len(prims))
    doc['buffers'].append(dict(byteLength=len(binary)))
    js=pad(json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode(),b' ')
    result=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(binary),len(js),0x4e4f534a)+js+struct.pack('<II',len(binary),0x004e4942)+binary
    dest=ROOT/'Blender/V53.2-F037-F130-MCP.glb';raw=dest.with_suffix('.partial')
    with raw.open('wb') as f:
        f.write(result);f.flush();os.fsync(f.fileno())
    verify(raw,info)
    os.replace(raw,dest)
    print(json.dumps(dict(path=str(dest),info=info,sha256=hashlib.sha256(result).hexdigest()),ensure_ascii=False))
def verify(path,info):
    result=path.read_bytes()
    tag,ver,size,n,kind=struct.unpack_from('<4sIIII',result)
    assert tag==b'glTF' and ver==2 and len(result)==size and kind==0x4e4f534a
    doc=json.loads(result[20:20+n]);length,t=struct.unpack_from('<II',result,20+n)
    assert length+n+28==size and t==0x004e4942 and doc['buffers'][0]['byteLength']==length
    def access(i):
        a=doc['accessors'][i];view=doc['bufferViews'][a['bufferView']]
        width={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        assert view['byteLength']==a['count']*width*4 and view['byteOffset']%4==0
        return np.frombuffer(result,dtype='<u4' if width==1 else '<f4',count=a['count']*width,offset=28+n+view['byteOffset']).reshape(-1,width)
    assert len(doc['nodes'])==4
    for i,k in enumerate(VARIANTS):
        count=0
        for p in doc['meshes'][i]['primitives']:
            pos=access(p['attributes']['POSITION']);nor=access(p['attributes']['NORMAL']);ix=access(p['indices'])
            assert np.isfinite(pos).all() and np.allclose(np.linalg.norm(nor,axis=1),1.,atol=1e-5)
            assert len(ix)%3==0 and ix.max()<len(pos) and pos.shape==nor.shape
            count+=len(ix)//3
        assert count==info[k]['triangles']
if __name__=='__main__':save()
