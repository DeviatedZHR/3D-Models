"""V53.5 X1 fixed-shell binding for the original S1 armature.
Run with Python after extracting bones.npz in Blender via bones535.py.
"""
from pathlib import Path
import sys,os,json
sys.dont_write_bytecode=True
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra

R=Path(__file__).resolve().parents[1]
T=R/'Temp';V=R.parent/'V53.3';X=R.parent/'V53.4/Temp/result.npz'
def smooth(t):
    v=np.clip(t,0.,1.)
    return v*v*(3-2*v)
def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-10)
def normals(p,f):
    n=np.zeros_like(p)
    a,b,c=p[f].transpose(1,0,2)
    cross=unit(np.cross(b-a,c-a))
    for i in range(3):np.add.at(n,f[:,i],cross)
    return unit(n)
def norm(a):
    return np.linalg.norm(a,axis=-1)
def graph(p,f):
    e=np.unique(np.sort(np.c_[f.ravel(),np.roll(f,1,axis=1).ravel()],axis=1),axis=0)
    e=np.vstack([e,e[:,::-1]])
    i,j=e.T;L=norm(p[i]-p[j])
    g=coo_matrix((L,(i,j)),shape=(len(p),len(p))).tocsr()
    w=1/np.maximum(L,.15)**1.4
    A=coo_matrix((w,(i,j)),shape=g.shape).tocsr()
    return g,diags(1/np.asarray(A.sum(axis=1)).ravel())@A
def neckjoin(p,f,neck,head):
    # The upper head continuation is S1/0009. Its bottom ring has 16 edges.
    # Place 4 extra points on long edges to retain the 20 existing X1 vertices.
    neck=np.roll(neck,-int(p[neck,1].argmax()))
    if p[neck[1],0]<0:neck=np.r_[neck[0],neck[:0:-1]]
    hid=np.array([36,34,29,26,24,22,20,18,19,109,111,113,115,117,120,125])
    headring=head[hid]
    i=np.array([0,1,2,2.5,3,3.5,4,5,6,7,8,9,10,11,12,12.5,13,13.5,14,15])
    target=(headring[np.floor(i).astype(int)]+headring[np.ceil(i).astype(int)])*.5
    delta=target-p[neck]
    g,A=graph(p,f)
    dist=dijkstra(g,indices=neck,min_only=True)
    gain=smooth(1-dist/29.)
    change=np.zeros_like(p);change[neck]=delta
    for k in range(24):
        change=(A@change)*gain[:,None];change[neck]=delta
    p=p+change
    p[neck]=target
    return p,dist,neck,hid,i
def pose(p,idx,ws,M):
    A=np.einsum('nk,nkij->nij',ws,M[idx])
    return np.einsum('nij,nj->ni',A[:,:3,:3],p)+A[:,:3,3]
def bind():
    a=np.load(X);p0=a['p'];f=a['f'];src=a['src']
    raw=np.load(V/'ProbeX/raw.npz');s=np.load(V/'Temp/S1.npz')
    d=np.load(V/'ProbeX/j.npz');b=np.load(T/'bones.npz')
    names=b['names'];S=s['ids'][s['part']]
    head=s['v'][0,S=='0009'].astype(float)
    p,dneck,neck,hid,arc=neckjoin(p0,f,a['neck'],head)
    Vmask=S=='0972'
    v=s['v'][0,Vmask].astype(float)
    h=s['f'];vf=np.cumsum(Vmask)[h[Vmask[h[:,0]]]]-1
    assert len(d['weights'])==len(v) and np.array_equal(d['tags'],names)
    N=d['names'].tolist()+['DEF-Head'];W=np.column_stack((d['weights'],np.zeros(len(v))))
    orig=raw['names'][raw['bones'][np.arange(len(raw['q'])),raw['ws'].argmax(1)]]
    tag=np.where(src>=0,orig[src],'')
    g,A=graph(p,f)
    x,y,z=p.T;u=abs(x)
    # Constrain each finger by surface distance to the original cutout. Avoid
    # Euclidean transfer from a neighboring digit or across the thumb web.
    fingers=['Index','Middle','Ring','Pinky','Thumb']
    D=[];H=[]
    for k,lab in zip(fingers,'人中薬小親'):
        ids=np.flatnonzero((np.char.find(tag,lab+'指')>=0)&(u>350))
        D.append(dijkstra(g,indices=ids,min_only=True))
        H.append(np.array([n.startswith('DEF-Finger_'+k) for n in N]))
    D=np.array(D).T;H=np.asarray(H)
    finger=np.argmin(D,1)
    hand=(u>370)&(z<994.)
    # Estimate on a same-side normal-compatible cloud. Align the horizontal
    # span of the leg with the target source but preserve the joint heights.
    probe=p.copy()
    leg=(z<990)&(u<200)
    probe[leg,0]-=np.sign(x[leg])*10*smooth((975-z[leg])/130.)*smooth((z[leg]-140)/240.)
    dist,nn=cKDTree(v).query(probe,24)
    normaldot=np.einsum('ik,ijk->ij',normals(p,f),normals(v,vf)[nn])
    score=np.exp(1.65*(np.clip(normaldot,-1,1)-1.))
    score*=np.where((v[nn,0]*x[:,None]<0)&(leg&(z<881))[:,None],0.,1.)
    fid=W@H.T
    select=hand&(D.min(1)<21.)
    if np.any(select):
        labels=finger[select]
        match=fid[nn[select],labels[:,None]]
        wrong=fid.sum(1)[nn[select]]-match
        score[select]*=(.02+match+.68*(1.-fid.sum(1)[nn[select]]))*np.exp(-8*wrong)
    scale=np.where(hand,2.0,np.where(leg,8.,7.))
    score/=np.maximum(dist,scale[:,None]*.5)**2
    score*=np.exp(-.5*(dist/(scale+dist[:,0]*.5)[:,None])**2)
    score/=np.maximum(score.sum(1,keepdims=True),1.e-50)
    B=np.einsum('ij,ijk->ik',score,W[nn])
    # Follow the surface through the deltoid, avoiding transfer of arm weights
    # into chest panels, and blend continuously through the thumb root.
    arm=np.flatnonzero((np.char.find(tag,'腕')>=0)&(u>105))
    trunk=np.flatnonzero(np.isin(tag,['上半身2','左胸上2','右胸上2'])&(u<105))
    da=dijkstra(g,indices=arm,min_only=True)
    dc=dijkstra(g,indices=trunk,min_only=True)
    dpath=smooth((da-dc+10.)/36.)*smooth((1340.-z)/80.)
    c=np.array([n.startswith(('DEF-Shoulder','DEF-UpperArm')) for n in N])
    loss=(B[:,c]*dpath[:,None]).sum(1)
    B[:,c]*=(1.-dpath[:,None]);B[:,N.index('DEF-Chest')]+=loss
    mask=np.where(hand,.25,np.where(leg,.32,.39))
    base=B.copy()
    for k in range(5):
        B=(.12*base+(.88-mask[:,None])*B+mask[:,None]*(A@B))
    for j,which in enumerate(H):
        factor=smooth((D[:,j]-D.min(1)-1.5)/10.)*smooth((26.-D.min(1))/11.)*hand
        B[:,which]*=1.-factor[:,None]
    # A narrow band may share thigh influences at the pelvis but not below it.
    for side,sg in [('L',1),('R',-1)]:
        which=np.array([n.startswith(('DEF-Thigh','DEF-Knee','V36-Rigid'))and n.endswith('.'+side)for n in N])
        B[:,which]*=1.-(smooth((910.-z)/45.)*smooth(-x*sg/8.))[:,None]
    # The neck is connected geometrically to a rigid DEF-Head lower contour.
    sw=smooth(1.-dneck/31.)
    B*=1.-sw[:,None];B[:,N.index('DEF-Head')]+=sw
    # Limit lateral skin gradients over the axillary fold.
    around=smooth((u-43)/44)*smooth((205-u)/41)*smooth((z-1185)/65)*smooth((1430-z)/55)
    active=np.flatnonzero(around>0);operator=A[active]
    for it in range(18):
        B[active]+=around[active,None]*.59*(operator@B-B[active])
    # Long weight falloff on the compression sides of deep knee and hip flexion.
    def distribution(z,center,width):
        t=np.clip((z-center)/width,-.5,.5)
        return .5+1.17*t-.68*t**3
    footmask=(u<210)&(z<1100)
    for side,sg in [('L',1),('R',-1)]:
        a=N.index('DEF-Thigh_1.'+side);t=N.index('DEF-Thigh_2.'+side)
        k=N.index('DEF-Knee_1.'+side);l=N.index('DEF-Knee_2.'+side)
        front=smooth((y-4)/30)*smooth((z-380)/62)*smooth((728-z)/55)*footmask*(sg*x>0)
        want=distribution(z,558.,265.)
        current=B[:,a]+B[:,t]
        move=(want-current)*front
        B[:,t]+=move;B[:,k]-=move
        Xmask=smooth((1.-y)/51)*smooth((z-790)/53)*smooth((1105-z)/74)*footmask
        want=(1.-distribution(z,959.,375.))*smooth((sg*x+24.)/48.)
        current=B[:,a]+B[:,t]
        move=(want-current)*Xmask
        B[:,a]+=move;B[:,N.index('DEF-Spine')]-=move
    B=np.maximum(B,0.)
    # Longitudinal medial saddle. Both legs have nearly coincident skin
    # there, so split the common thigh field across X instead of nearest side.
    saddle=smooth((z-845.)/36.)*smooth((1030.-z)/65.)*smooth((55.-u)/28.)
    sleft=smooth((x+32.)/64.)
    for part in ['DEF-Thigh_1','DEF-Thigh_2']:
        l,r=[N.index(part+'.'+k) for k in 'LR']
        both=(B[:,l]+B[:,r])
        B[:,l]+=(both*sleft-B[:,l])*saddle
        B[:,r]=both-B[:,l]
    K=np.argsort(-B,axis=1,kind='stable')[:,:4]
    ws=np.take_along_axis(B,K,axis=1);ws[ws<.0002]=0
    ws/=ws.sum(1,keepdims=True)
    idx=np.array([list(names).index(n) for n in N],dtype='i')[K]
    assert np.isfinite(ws).all() and np.allclose(ws.sum(1),1.)
    assert np.all(ws[neck,0]==1.) and np.all(names[idx[neck,0]]=='DEF-Head')
    A0=np.einsum('nk,nkij->nij',ws,b['bind'][idx])
    p_bind=np.linalg.solve(A0[:,:3,:3],(p-A0[:,:3,3])[:,:,None])[:,:,0]
    assert np.max(abs(p-pose(p_bind,idx,ws,b['bind'])))<1.e-8
    np.savez_compressed(T/'rigalt.npz',p=p,f=f,names=names,idx=idx,ws=ws,p_bind=p_bind,neck=neck,head_indices=hid,head_arc=arc)
    print('rig',len(p),len(f),'modified',np.count_nonzero(norm(p-p0)>0.),'mm',norm(p-p0).max(),flush=True)
if __name__=='__main__':bind()

