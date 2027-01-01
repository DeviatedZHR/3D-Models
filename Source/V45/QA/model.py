"""Decoder separate from the authoring code. Frames are zero-based."""
from pathlib import Path
import gzip,hashlib,json,struct
from scipy.spatial.transform import Rotation
import numpy as np
from geometry import build_forest,skin
P=Path(__file__).resolve().parent
A=P.parent/'Site'/'assets'
M=P.parent/'Motion'
H=[844,848];B=[849,850];C=[940,944,946];U=[941,942];S=[938,939];R=[948,949,950];G=[951,952,953]
CLOTH=C+U+S+R+[947]
GROUPS=[
 ('hand_main',H,C),('hand_scarf',H,R),('hand_metal',H,G),('hand_body',H,B),
 ('cuff_main',U,C),('sleeve_main',S,C),('sleeve_scarf',S+U,R),('body_main',B,C),
 ('overlap',C,C),('sleeve_metal',U+S,G),('hair_shoulder',[1001],S+[937,940,943,947])]
NAMES=[r[0]for r in GROUPS]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load():
    data=json.loads((A/'model.json').read_bytes())
    b=gzip.decompress((A/'character.glb.gz').read_bytes())
    assert hashlib.sha256(b).hexdigest()==data['assetHash']
    size=struct.unpack_from('<I',b,12)[0]
    glb=json.loads(b[20:20+size]);base=28+size
    prim=glb['meshes'][0]['primitives']
    def read(number,dtype,count):
        q=glb['accessors'][number]
        at=glb['bufferViews'][q['bufferView']].get('byteOffset',0)+q.get('byteOffset',0)
        return np.frombuffer(b,dtype=dtype,count=count,offset=base+at)
    v=read(prim[0]['attributes']['POSITION'],'u1',36*data['n']).reshape(-1,36)
    p=v.view('<f4')[:,:3].astype('d')*1000
    ids=v[:,24:28].copy()
    w=v.view('<u2')[:,14:18].astype('d')/65535
    assert np.isfinite(p).all() and abs(w.sum(1)-1).max()<1.e-4
    tri=np.concatenate([read(u['indices'],'<i4',d['count'])for u,d in zip(prim,data['draw'])]).reshape(-1,3)
    slot=np.concatenate([np.full(d['count']//3,d['kind'],int) for d in data['draw']])
    obj=np.full(len(p),-1,int)
    for s,(start,n)in data['objs'].items():obj[start:start+n]=int(s[5:])
    assert obj.min()>=0 and (obj[tri[:,0]]==obj[tri[:,1]]).all() and (obj[tri[:,1]]==obj[tri[:,2]]).all()
    pivot=np.array([k['pivot']for k in data['rig']])*1000
    bone=[k['name']for k in data['rig']]
    hand=np.ones(len(p),bool)
    for k,s in zip(H,['R','L']):
        q=pivot[bone.index('DEF-Wrist.'+s)]
        d=pivot[bone.index('DEF-Finger_Middle1.'+s)]-q
        hand[obj==k]=(p[obj==k]-q)@(d/np.linalg.norm(d))>15
    labels=obj[tri[:,0]].copy()
    labels[slot==4]=1001
    labels[np.isin(slot,[9,11])]=-1
    valid=set(sum([x+y for _,x,y in GROUPS],[]))
    labels[~np.isin(labels,list(valid)+[-1])]=0
    rows,nodes,roots=build_forest(p,tri,labels)
    t=tri[rows]
    allow=hand[t].sum(1)>=2
    eyes=np.arange(8)*np.pi/4
    pitch=(-1.)**np.arange(8)*np.radians(8)
    eyes=np.stack((np.sin(eyes)*np.cos(pitch),-np.cos(eyes)*np.cos(pitch),np.sin(pitch)),1)
    eyes[np.abs(eyes)<1.e-12]=1.e-14
    axes=np.r_[np.eye(3)+1.e-11,-np.eye(3)-1.e-11]
    indices=[]
    pairs=[]
    for g,(name,first,second) in enumerate(GROUPS):
        for x in first:
            for y in second:
                if name=='overlap' and x>=y:continue
                lo=len(indices)
                check=x in H+B and y not in B
                if check:indices.extend(np.unique(tri[labels==y]))
                pairs.append([roots[x],roots[y],g,x in H,check,lo,len(indices)])
    cloth_tri=tri[np.isin(labels,CLOTH)]
    a,b,c=p[cloth_tri].transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    norm=np.linalg.norm(normal,axis=1)
    cloth_tri=cloth_tri[norm>1e-10];normal=normal[norm>1e-10];norm=norm[norm>1e-10]
    n0=np.c_[normal/norm[:,None],norm]
    # Weld coincident UV seams only to identify adjacency; no position is altered.
    _,compact=np.unique(p.round(5),axis=0,return_inverse=True)
    adj=[];links={}
    for j,(x,y,z) in enumerate(compact[cloth_tri]):
        for edge in ((x,y),(y,z),(z,x)):
            pair=tuple(sorted(edge))
            if pair in links:
                i=links[pair]
                if np.dot(n0[i,:3],n0[j,:3])>np.cos(np.pi/12):adj.append([i,j])
            else:links[pair]=j
    return dict(p=p,ids=ids,w=w,pivot=pivot,obj=obj,
                collision=(t,nodes,np.array(pairs,'i'),allow,eyes,axes,np.array(indices,'i'),len(GROUPS)),
                quality=(cloth_tri,n0,np.array(adj,'i')),vertices=np.flatnonzero(np.isin(obj,CLOTH)),
                hand=np.flatnonzero(hand&np.isin(obj,H)),
                shoes=[np.flatnonzero(obj==s)for s in [962,964]])

def matrices(c,model):
    n=int(c['frames'])
    q=np.fromfile(M/(c['id']+'.bin'),'<f4').reshape(n,156,7)
    assert np.isfinite(q).all() and np.abs(np.linalg.norm(q[:,:,:4],axis=2)-1).max()<.001
    r=Rotation.from_quat(q[:,:,:4].reshape(-1,4)).as_matrix().reshape(n,156,3,3)
    offset=q[:,:,4:].astype('d')*1000-np.einsum('nbij,bj->nbi',r,model['pivot'])
    m=np.concatenate((r,offset[...,None]),3)
    # Mirror the web Float32 matrix palette, in millimeters.
    m[:,:,:,3]/=1000
    m=m.astype('f4').astype('d')
    m[:,:,:,3]*=1000
    return m

def decoded(c):
    result={}
    for name in ['pose','collision']:
        path=A/'lab'/(c['id']+'-'+name+'.gz')
        b=gzip.decompress(path.read_bytes())
        base=4+struct.unpack_from('<I',b)[0]
        lo,hi,groups=json.loads(b[4:base])
        assert lo==0 and hi==c['frames']-1
        for tag,obj,rows,n in groups:
            assert tag==name
            ids=np.frombuffer(b,'<u4',n,base);base+=n*4
            count=len(rows)*n*3
            delta=np.frombuffer(b,'<i2',count,base).reshape(len(rows),n,3);base+=count*3
            for j,f in enumerate(rows):
                result.setdefault(f,[]).append((ids,delta[j]))
        assert base==len(b)
    return result

def apply(V,blocks):
    for ids,delta in blocks:
        V[ids]+=delta*.01
    return V
