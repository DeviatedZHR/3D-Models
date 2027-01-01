"""V50 upper garment, local UV processing on the V49 master atlas and both decoded WebP atlases.
Use: python -B Fabric/repaint.py. Read-only V49 inputs are included under Source.
"""
from pathlib import Path
import sys, json, hashlib, gzip
import cv2 as cv
import numpy as np
here=Path(__file__).resolve().parent
model=here.parents[1]/'Model'
web=model/'Web'
cv.setNumThreads(2)
src=here.parent/'Source'
def read(p):return cv.imdecode(np.frombuffer(p.read_bytes(),np.uint8),cv.IMREAD_COLOR)[...,::-1].copy()
def store(p,a):
 option=[int(cv.IMWRITE_WEBP_QUALITY),101] if p.suffix=='.webp' else [int(cv.IMWRITE_PNG_COMPRESSION),3]
 p.write_bytes(cv.imencode(p.suffix,a[...,::-1],option)[1].tobytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def glb():
    """GLB stores top down row fractions. Browser flips buffer V and image rows together."""
    payload=gzip.decompress((web/'character-static.glb.gz').read_bytes())
    size=int.from_bytes(payload[12:16],'little')
    desc=json.loads(payload[20:20+size])
    def accessor(index):
        a=desc['accessors'][index];view=desc['bufferViews'][a['bufferView']]
        head=28+size+view.get('byteOffset',0)+a.get('byteOffset',0)
        dt=np.dtype({5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        return np.ndarray((a['count'],{'VEC2':2,'SCALAR':1,'VEC3':3}[a['type']]),dtype=dt,buffer=payload,offset=head,strides=(view.get('byteStride',dt.itemsize),dt.itemsize))
    pr=desc['meshes'][0]['primitives']
    uv=accessor(pr[0]['attributes']['TEXCOORD_0']);pos=accessor(pr[0]['attributes']['POSITION'])
    meta=json.loads((web/'static-full.json').read_bytes())
    ix={s['slot']:accessor(p['indices']).reshape(-1,3) for s,p in zip(meta['draw'],pr) if s['paint']==4}
    assert set(ix)==set(range(10,20))
    return uv,pos,ix,meta['objs']
UV,XYZ,tri,objs=glb()
def masks(size):
    own=np.zeros((size,size),np.uint8)
    for slot in (12,19):
        for p in np.rint(UV[tri[slot]]*size-.5).astype(np.int32):
            cv.fillConvexPoly(own,p,slot)
    # Subpixel padding only into unassigned UV gutters. Re-rasterize other islands last.
    own=cv.dilate(own,np.ones((5,5),np.uint8),iterations=1)
    for slot in sorted(set(tri)-{12,19}):
        for p in np.rint(UV[tri[slot]]*size-.5).astype(np.int32):
            cv.fillConvexPoly(own,p,0)
    return own
def smooth(v,lo,hi):
    t=np.clip((v-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)
def color(orig,own):
    mask=own>0;x=orig[mask].astype(np.float32)
    r,g,b=x.T
    # Exclude neutrals, silver, insignia and edges. Keep dark piping and milky near-white intact.
    m=smooth(b-r,40,67)*smooth(b-g,23,43)*smooth(g-r,1,9)*smooth(g,31,57)*(1-smooth(r,154,180))
    strength=np.where(own[mask]==12,0.40*(1-smooth(g,88,120)),1.)
    m*=strength
    # Paint in the authored sRGB domain. A monotone shoulder compresses the two broad pale-blue
    # highlights while preserving seams and absolute luminance differences on dark folds.
    target=np.column_stack([np.interp(x[:,j],u,v) for j,(u,v) in enumerate((
       ([0,27,42,60,85,125,155,255],[0,27,39,54,61,70,86,205]),
       ([0,43,66,83,105,149,173,255],[0,43,62,78,86,96,110,207]),
       ([0,85,135,158,183,218,237,255],[0,85,129,151,160,170,186,204])))])
    out=orig.copy();out[mask]=np.rint(x+m[:,None]*(target-x)).clip(0,255).astype(np.uint8)
    return out
def stats(src,out,own):
    touched=np.any(src!=out,axis=2)
    assert not touched[own==0].any()
    assert not touched[(src.min(2)>180)].any()
    result={'size':len(src),'changed':int(touched.sum()),'K19':int(touched[own==19].sum()),'K12':int(touched[own==12].sum()),'outside':int(touched[own==0].sum()),'neutralLightChanged':int(touched[src.min(2)>180].sum())}
    # Report fixed, area-weighted triangle-center samples from the blue fabric. Identical samples
    # are compared on both sides. Front and rear split by rest Y. Report in sRGB 0–255.
    def weighted(x,w):
        def get(v):
            idx=np.argsort(v);cum=np.cumsum(w[idx]);return v[idx[np.searchsorted(cum,cum[-1]*np.array([.1,.5,.9]))]].tolist()
        return np.array([get(v) for v in x.T]).T.tolist()
    for slot in (10,12,13,19):
        idx=tri[slot];p=XYZ[idx];m=p.mean(1);a=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=-1)
        u=(UV[idx].mean(1)*len(src)).astype(int)
        c=src[u[:,1],u[:,0]].astype(int);d=out[u[:,1],u[:,0]]
        tests={'front':(m[:,1]<0)&(m[:,2]>1.05),'back':(m[:,1]>=0)&(m[:,2]>1.05)} if slot==10 else {'left':m[:,0]>0,'right':m[:,0]<=0}
        for name,sel in tests.items():
            valid=(c[:,2]-c[:,0]>48)&(c[:,2]>85)&sel
            result[str(slot)+'_'+name]={'tri':int(valid.sum()),'p10_50_90_before':weighted(c[valid],a[valid]),'p10_50_90_after':weighted(d[valid],a[valid])}
    return result
def main():
    report={}
    for size,files in ((4096,['Material_upper_body.png','Material_upper_body-hd.webp']),(2048,['Material_upper_body.webp'])):
        own=masks(size)
        for f in files:
            target=here/f
            im=read(src/f);assert im.shape==(size,size,3)
            out=color(im,own)
            store(target,out)
            assert np.array_equal(read(target),out)
            record=stats(im,out,own)
            if f.endswith('.png'):
                marked=np.zeros((size,size,3),np.uint8)
                changed=np.any(im!=out,axis=2);marked[(own==19)&changed]=(59,138,204);marked[(own==12)&changed]=(240,174,79)
                store(here/'Mask.png',marked)
            record.update({'sourceSHA256':digest(src/f),'outputSHA256':digest(target),'outputBytes':target.stat().st_size})
            report[f]=record
            print(f,record['changed'],record['outputBytes'],record['19_left'],record['19_right'],flush=True)
    (here/'measurements.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
