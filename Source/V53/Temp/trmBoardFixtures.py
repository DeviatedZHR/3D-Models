import sys,os,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=root/'Temp/trmB'
src.mkdir(exist_ok=True)
(src/'Audit').mkdir(exist_ok=True)
(src/'Review/Study').mkdir(parents=True,exist_ok=True)
os.environ['NUMBA_CACHE_DIR']=str(src/'numba')
sys.path.insert(0,str(root/'Tools'))
import numpy as np,area53 as a, raster53 as ras
ras.R=src/'Review/Study';cache=ras.U
res={}
for k in ['C3','D','X']:
    ref=k in 'DX';ras.U=cache if ref else root.parent/'V52.16/Temp'
    res[k]=a.stats(k)
    d=ras.load(k);f,v,fs,cloth,coats,_=a.load_source(k)
    neutral=v[1] if ref else np.load(ras.U/'naturalC3.npz')['v'][0]
    p=v[37];tri=f if fs is None else fs[37]
    shades=np.array([[64,125,152],[57,183,162],[251,214,117],[243,141,65],[223,57,61]],'f')
    base=ras.stress(v[1],tri[cloth]);ratings=np.where(base>2,ras.stress(p,tri[cloth])/base,1).max(1)
    cols=np.tile(np.array([126,142,160],'f'),(len(tri),1))
    cols[cloth]=shades[np.searchsorted(np.array([1.12,1.25,1.5,2.],'f'),ratings,side='right')]
    if not ref:f=f[d['labels'][f[:,0]]!='0012']
    names=[k] if ref else ['P0','P3']
    for key in names:
        ras.save(ras.render(neutral,f,0,540,920,760,(0,0,1220),'clay'),key+'-detail0',96)
        ras.save(ras.render(p,tri,0,630,920,760,(0,0,1250),'heat',facecolors=cols),key+'-hot37',96)
res.update(P0=res['C3'],P3=res['C3'])
(src/'Audit/area53.json').write_text(json.dumps(dict(pixels=73600,region=dict(x=[-160,160],z=[1090,1320],frames=[1,73],pitch_mm=1),models=res)))

