"""V53.3. Relaxed-arm continuous flank shaping. All distances in mm.
No changes to skin, rig or rest geometry. The paired closure strip moves
with the coat and sleeve outlines. This also covers the left arm held during a wave.
"""
import numpy as np
names=('0940','0938','0939','0943')
def sm(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def field(p,tag,strength=1.):
    x,y,z=p.T;u=np.abs(x)
    # A common displacement for both edges of the sewn return.
    u0=np.clip(u-134.,-8,11)
    z=z+u0*(1.02*sm((z-1234)/13)-1.86*sm((1234-z)/14)*sm((z-1170)/22))
    a=np.where(z>=1239.,30.,41.)
    amount=18.*np.exp(-((z-1239.)/a)**2)*sm((z-1159.)/28)*sm((1301.-z)/25)
    local=sm((z-1234.)/11.)*sm((1275.-z)/15.)
    amount+=(15.35-.362*(z-1251.)-amount)*local
    reach=sm((u-94.)/33.)*sm((190.-u)/39.)*sm((91.-np.abs(y))/41.)
    # Ease the return into the rear panel and spread change over its bias.
    reach*=1.-.375*sm((y-14.)/33.)*sm((z-1235.)/21.)
    dx=-np.sign(x)*amount*reach*strength
    return np.column_stack([dx,0.*dx,0.*dx])
def apply(sc,ob,strength=1.):
    from sleeve12 import spin,mesh,points,frame
    frame(sc,171)
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    data={}
    for n in names:
        o=ob[n];sk=o.data.shape_keys
        p=points(mesh(o));d=field(p,n,strength)
        m=np.linalg.norm(d,axis=1)>.0001
        A=spin(rig,o)[m]
        fix=np.einsum('ijk,ik->ij',np.linalg.inv(A),d[m])
        for name in ('V523_RelaxFit','529 · 左臂保留垂放'):
            k=sk.key_blocks.get(name)
            if k is None:continue
            idx=p[m,0]>0 if name.startswith('529') else np.ones(m.sum(),bool)
            ar=np.empty_like(p,dtype='f')
            k.data.foreach_get('co',ar.ravel())
            ar[np.flatnonzero(m)[idx]]+=fix[idx]*.001
            k.data.foreach_set('co',ar.ravel())
        sk.update_tag();o.data.update();o.update_tag()
        data[n]=dict(moved=int(m.sum()),peak_mm=round(float(np.linalg.norm(d,axis=1).max()),3))
    frame(sc,0)
    return data

from pathlib import Path
import json
def select_reference(k,side):
    old=Path(__file__).resolve().parents[2]
    b=dict(np.load(old/'V52.9/Temp/ref'/(k+'.npz')))
    d=dict(np.load(old/'V53.2/Temp'/('refs'+k+'.npz')))
    v=d['v'][list(d['frames']).index(1)].astype('d')
    f=d['f']
    arm=b['n'].tolist().index(('右' if side=='R' else '左')+'腕')
    def child(i):
        while i>=0:
            if i==arm:return True
            i=b['parents'][i]
        return False
    weights=(np.array([child(i) for i in range(len(b['parents']))])[b['ids']]*b['ws']).sum(1)
    valid=(d['part'][f]==10).all(1)&(weights[f].mean(1)>.45)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    ff=f[valid];p=d['v'][0]
    _,rev=np.unique(np.round(p[ff].reshape(-1,3),3),axis=0,return_inverse=True)
    edges=rev.reshape(-1,3)
    _,labels=connected_components(coo_matrix((np.ones(edges.size),(edges.ravel(),edges[:,[1,2,0]].ravel()))),directed=False)
    keep=labels[edges[:,0]]
    a=np.bincount(keep).argmax()
    return v[ff[keep==a]]
def profile(tri,side,zs):
    sign=1 if side=='L' else -1
    tri=tri[(tri[:,:,2].max(1)>=min(zs))&(tri[:,:,2].min(1)<=max(zs))]
    a=tri.reshape(-1,3);b=tri[:,[1,2,0]].reshape(-1,3)
    out=[]
    for z in zs:
        cut=(a[:,2]>z)!=(b[:,2]>z)
        x,y=a[cut],b[cut]
        q=sign*(x[:,0]+(z-x[:,2])/(y[:,2]-x[:,2])*(y[:,0]-x[:,0]))
        q=q[q>0]
        out.append([round(float(q.min()),3),round(float(q.max()),3)] if len(q) else [None,None])
    return np.array(out)

def report():
    root=Path(__file__).resolve().parents[1]
    zs=list(range(1255,1139,-5))
    dct=dict(z=zs,models={},units='mm',note='R = character right (viewer left), L = character left. Each side stores [height, inner radius, outer radius, body-side garment radius]. R1/S0..3 relaxed H2 F171 projection of sleeves 0938/0939 and 0940. D/X F001 matching poses, dominant arm (>45% mean triangle weight of arm descendants), largest spatial component of Cloth1 after welding to .001 mm. PMX garment radius is omitted because the reference panels and adjacent materials cannot be consistently segmented. MAE for 11 horizontal cuts from Z1240 to Z1190, both inclusive. Negative inner change Z1190 minus Z1240 means inward turn.')
    for k in ['R1','S0','S1','D','X']:
        ref=k in ['D','X']
        rd={}
        if not ref:
            folder=root.parent/'V53.2/Temp' if k=='R1' else root/'Temp'
            if not (folder/f'natural{k}.npz').exists():continue
            with np.load(folder/(k+'.npz'))as d,np.load(folder/('natural'+k+'.npz'))as a:
                v=a['v'][0].astype('d');f=d['f'];lab=d['ids'][d['part']][f[:,0]]
                coat=v[f[lab=='0940']]
        for side,tag in [('R','0939'),('L','0938')]:
            tri=select_reference(k,side) if ref else v[f[lab==tag]]
            pr=profile(tri,side,zs)
            c=[None]*len(zs) if ref else profile(coat,side,zs)[:,1].tolist()
            rd[side]=[[z,float(row[0]),float(row[1]),body] for z,row,body in zip(zs,pr,c)]
        dct['models'][k]=rd
    stats=dct['summary']={}
    region=(np.array(zs)<=1240)&(np.array(zs)>=1190)
    for k,rd in dct['models'].items():
        stats[k]={}
        for side,rows in rd.items():
            p=np.array(rows,float)[region,1]
            g=stats[k][side]=dict(x1240=p[0],x1190=p[-1],inner_change=round(float(p[-1]-p[0]),3))
            for ref in ('D','X'):
                other=np.array(dct['models'][ref][side],float)[region,1]
                g['mae_'+ref]=round(float(np.abs(p-other).mean()),3)
        print(k,stats[k],flush=True)
    r=root/'Audit'/'flank.json'
    p=r.with_suffix('.partial')
    p.write_text(json.dumps(dct,ensure_ascii=False,indent=2,allow_nan=False),'utf-8')
    p.replace(r)
if __name__=='__main__':report()

