"""V53.2: projected extension mask, fixed frontal window, and material-space check.

Run python -B -X utf8 Tools/area532.py. Use --test for a non-writing check
against the unchanged Q1, D and X sources. No color sampling or antialiasing.
"""
from pathlib import Path
import sys, os, math, json, time
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['NUMBA_NUM_THREADS']='1'
import numpy as np
from numba import njit
import cv2
cv2.setNumThreads(1)
ROOT=Path(__file__).resolve().parents[1]
TEMP=ROOT/'Temp'
WIDTH,HEIGHT=320,230
PIXELS=WIDTH*HEIGHT
CLOTH=['0937','0938','0939','0940','0943','0974','Dress','0935','0936','0941','0942','Cascade','Middle','Turn']
KEYS=('yellow','cloth','boxPct','clothPct','largest','flankPct','coatPct')

@njit(cache=False)
def first_hit(pts,tri):
    # Camera basis (X, -Z, -Y) as in raster532.render at angle zero.
    # Non-cloth is rasterized too, so scarves/hair/ornaments can occlude cloth.
    zbuffer=np.full((HEIGHT,WIDTH),-1e5,np.float32)
    visible=np.full((HEIGHT,WIDTH),-1,np.int32)
    for k in range(len(tri)):
        i,j,m=tri[k,0],tri[k,1],tri[k,2]
        x,y,z=pts[i,0],pts[i,1],pts[i,2]
        u,v,w=pts[j,0],pts[j,1],pts[j,2]
        a,b,c=pts[m,0],pts[m,1],pts[m,2]
        x0=max(0,math.ceil(min(x,u,a)));x1=min(WIDTH-1,math.floor(max(x,u,a)))
        if x1<x0:continue
        y0=max(0,math.ceil(min(y,v,b)));y1=min(HEIGHT-1,math.floor(max(y,v,b)))
        if y1<y0:continue
        du,dv,da,db=u-x,v-y,a-x,b-y
        den=du*db-dv*da
        if abs(den)<1e-7:continue
        rx,ry,sx,sy=db/den,-da/den,-dv/den,du/den
        for p in range(y0,y1+1):
            for q in range(x0,x1+1):
                r=rx*(q-x)+ry*(p-y)
                s=sx*(q-x)+sy*(p-y)
                t=1.-r-s
                if min(r,s,t)<-1e-6:continue
                zc=z*t+w*r+c*s
                if zc<=zbuffer[p,q]:continue
                zbuffer[p,q]=zc
                visible[p,q]=k
    return visible

def lengths(q):
    return np.maximum(.001,np.linalg.norm(q-np.roll(q,1,axis=1),axis=-1))

def largest_piece(mask):
    if not np.any(mask):return 0
    count,_,stats,_=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=8)
    return int(stats[1:,cv2.CC_STAT_AREA].max()) if count>1 else 0

def pct(a,b):
    return round(float(a)/float(b)*100,3) if b else None

def sample(frame,neutral,tri,cloth,coats):
    # Half-pixel centers at X=-159.5 ... 159.5, Z=1319.5 ... 1090.5.
    pts=np.empty_like(frame,dtype=np.float32)
    pts[:,0]=frame[:,0]+159.5
    pts[:,1]=1319.5-frame[:,2]
    pts[:,2]=-frame[:,1]
    index=first_hit(pts,tri)
    # As in film532.py, the current pose's triangulation indexes both frames.
    fg=tri[cloth]
    flat=neutral[fg]
    rest=lengths(flat)
    hot=np.where(rest>2.,lengths(frame[fg])/rest,1.).max(1)>=1.25
    code=np.zeros(len(tri)+1,np.uint8)
    code[:-1][cloth]=1+hot.astype(np.uint8)
    seen=code[index]
    yellow=seen==2
    n=int(yellow.sum());total=int(np.count_nonzero(seen))
    biggest=largest_piece(yellow)
    assert 0<=biggest<=n<=total<=PIXELS and total>0
    center=flat.mean(axis=1)
    x,y,z=center.T
    side=(50<=abs(x))&(abs(x)<=150)&(1110<=z)&(z<=1340)&(y<0)
    subset=flat[side]
    ar=np.linalg.norm(np.cross(subset[:,1]-subset[:,0],subset[:,2]-subset[:,0]),axis=-1)*.5
    over=hot[side]
    coat=coats[cloth][side]
    return dict(yellow=n,cloth=total,boxPct=pct(n,PIXELS),clothPct=pct(n,total),
                largest=biggest,flankPct=pct(ar[over].sum(),ar.sum()),
                coatPct=pct(ar[over&coat].sum(),ar[coat].sum()))

def load_source(k):
    ref=k in ('D','X')
    base=ROOT.parent/'V53.1'/'Temp' if k=='Q1' else TEMP
    meta=base/(('refs' if ref else '')+k+'.npz')
    film=base/f'film{k}.npy'
    if ref:
        film=ROOT.parent/'V52.13'/'Temp'/film.name
    v=np.load(film,mmap_mode='r')
    assert v.dtype==np.float32 and len(v)>73
    tri_file=base/f'tris{k}.npy'
    frames=None if ref else np.load(tri_file,mmap_mode='r')
    with np.load(meta) as d:
        f=np.ascontiguousarray(d['f'],np.int32)
        assert ref or (len(frames)>73 and f.shape==frames.shape[1:])
        part=d['part']
        assert len(part)==v.shape[1] and f.min()>=0 and f.max()<len(part)
        if ref:
            cloth=((part>=10)&(part<=13))[f].all(1)
            coat=np.zeros(len(f),bool)
        else:
            tag=d['ids'][part]
            cloth=np.isin(tag,CLOTH)[f].all(1)
            coat=tag[f[:,0]]=='0940'
        landmarks=[]
        for j,points in zip(d['frames'],d['v']):
            if j>73:continue
            delta=float(np.max(np.abs(v[j]-points)))
            assert delta<.001,(k,j,delta)
            landmarks.append(int(j))
        assert {1,13,25,37}.issubset(landmarks)
    src=dict(meta=str(meta.relative_to(ROOT.parent)),film=str(film.relative_to(ROOT.parent)),
             tri=None if ref else str(tri_file.relative_to(ROOT.parent)),checked=landmarks)
    return f,v,frames,cloth,coat,src

def stats(k):
    start=time.perf_counter()
    f,v,fs,cloth,coat,source=load_source(k)
    values={}
    for j in range(1,74):
        tri=f if fs is None else fs[j]
        assert tri.min()>=0 and tri.max()<len(v[j]) and np.isfinite(v[j]).all()
        values[j]=sample(v[j],v[1],tri,cloth,coat)
    assert values[1]['yellow']==0
    out=dict(source=source,frames=values,mean={},peak={},peakFrame={})
    for key in KEYS:
        rows=[r[key] for r in values.values()]
        if rows[0] is None:
            assert all(val is None for val in rows)
            for field in ('mean','peak','peakFrame'):out[field][key]=None
        else:
            out['mean'][key]=round(sum(rows)/len(rows),3)
            out['peak'][key]=max(rows)
            out['peakFrame'][key]=int(np.argmax(rows)+1)
    print(k,'F037',values[37],'mean',out['mean'],'seconds',round(time.perf_counter()-start,2),flush=True)
    return out

def validate():
    # Two superposed triangles test the front-facing depth order, regardless of input order.
    p=np.array([[0,0,0],[10,0,0],[0,10,0],[0,0,1],[10,0,1],[0,10,1]],dtype=np.float32)
    t=np.array([[0,1,2],[3,4,5]],np.int32)
    a=first_hit(p,t);b=first_hit(p,t[::-1].copy())
    assert a[2,3]==1 and b[2,3]==0 and a[20,20]==-1
    assert largest_piece(np.eye(5,dtype=bool))==5
    assert largest_piece(np.array([[1,1,0,1],[1,1,0,0]],bool))==4

def main():
    test='--test' in sys.argv
    validate()
    keys=['R0','D','X'] if test else ['R0','R1','D','X']
    out=dict(pixels=PIXELS,region=dict(x=[-160,160],z=[1090,1320],pitch_mm=1,camera='-Y to +Y',frames=[1,73]),
             method='Orthographic pixel centers, closest opaque triangle across all parts. Cloth labels and per-face maximum edge ratio follow film532.py. Use only edges longer than 2 mm in F001. Count ratios >=1.25. Eight-neighbor connected components. No color interpolation or antialiasing.',
             fields=dict(yellow='Visible high-extension cloth pixels. Each pixel covers 1 projected mm².',
                         cloth='All visible cloth pixels.',boxPct='100*yellow/73600',clothPct='100*yellow/cloth',
                         largest='Largest high-extension 8-connected patch, projected mm².',
                         flankPct='Percent extended by F001 surface area. All garment layers, no occlusion. F001 face centers at 50<=abs(X)<=150, 1110<=Z<=1340, Y<0.',
                         coatPct='Like flankPct, limited to 0940. Null for D and X.'),
             aggregation='Arithmetic mean of frame values. Peak frames use earliest maximum. F001 to F073 inclusive.',
             models={k:stats(k)for k in keys})
    if not test:
        dest=ROOT/'Audit'/'area532.json'
        dest.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
        check=json.loads(dest.read_bytes())
        assert list(check['models'])==keys and all(len(m['frames'])==73 for m in check['models'].values())

if __name__=='__main__':main()
