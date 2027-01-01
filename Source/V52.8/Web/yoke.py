"""V52.8 support cover check. Run Tools/project.py first. No images are generated."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from numba import njit

D=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser()
ap.add_argument('--verify',action='store_true')
ap.add_argument('--test',action='store_true')
args=ap.parse_args()
archive=D/'Temp/project.npz'
meta=json.loads((D/'Audit/build.json').read_bytes())
blend=next((D/'Blender').glob('*.blend'))
assert meta['sha256']==hashlib.sha256(blend.read_bytes()).hexdigest()
p=np.load(archive,allow_pickle=False)
def unproject(tris):
    """Undo the Blender ortho projection from Tools/project.py, preserving triangle vertices."""
    x,y,v=tris.T
    r,t=np.deg2rad([5.87,20.5])
    u=(x-720.)/3.6
    w=(610.5-y)/3.6
    X=u*np.cos(r)+w*np.sin(r)
    H=-u*np.sin(r)+w*np.cos(r)
    F=8000.-50050.-49950.*v  # 8 m distance, 0.1 to 100 m clip range
    D=141.-H*np.sin(t)+F*np.cos(t)
    Z=1317.+H*np.cos(t)+F*np.sin(t)
    return np.stack((X,D,Z),axis=0).T

# Sub-micron origin shift from float projection. First triangle, vertex 0, RR2 control.
origin=np.load(D/'Mapping/Rest.npz')['RR2_Metal_position'][0]*[1000,-1000,1000]
shift=origin-unproject(p['RR2_Metal'])[0,0]
assert abs(shift).max()<.002,shift
step=.125
left,right,low,high=-36,36,1313,1340
@njit(cache=False)
def raster(tris,step):
    """Sample each triangle on an isotropic grid. Keep the foremost surface on each line."""
    h=round((high-low)/step)+1
    w=round((right-left)/step)+1
    z=np.full((h,w),-np.inf)
    for t in tris:
        x0=max(0,int(np.ceil((min(t[0,0],t[1,0],t[2,0])-left)/step)))
        x1=min(w-1,int(np.floor((max(t[0,0],t[1,0],t[2,0])-left)/step)))
        y0=max(0,int(np.ceil((min(t[0,1],t[1,1],t[2,1])-low)/step)))
        y1=min(h-1,int(np.floor((max(t[0,1],t[1,1],t[2,1])-low)/step)))
        if x0>x1 or y0>y1:continue
        a=t[0];b=t[1]-a;f=t[2]-a
        det=b[0]*f[1]-b[1]*f[0]
        if abs(det)<1e-11:continue
        for y in range(y0,y1+1):
            dy=y*step+low-a[1]
            for x in range(x0,x1+1):
                dx=x*step+left-a[0]
                m=(dx*f[1]-dy*f[0])/det
                n=(dy*b[0]-dx*b[1])/det
                if m>=-1.e-9 and n>=-1.e-9 and m+n<=1.000000001:
                    z[y,x]=max(z[y,x],a[2]+b[2]*m+f[2]*n)
    return z
def sample(parts,deg):
    t=np.deg2rad(deg);sn,cs=np.sin(t),np.cos(t)
    def view(part):
        x,d,z=parts[part].T
        h=1317+(z-1317)*cs-(d-141)*sn
        b=141+(z-1317)*sn+(d-141)*cs
        if part=='Seat':
            assert left<=x.min() and x.max()<=right and low<=h.min() and h.max()<=high
        return raster(np.ascontiguousarray(np.stack([x,h,b],axis=0).T),step)
    seat,metal=view('Seat'),view('Metal')
    sampled=np.isfinite(seat)
    both=sampled&np.isfinite(metal)
    gap=np.full_like(seat,np.inf)
    gap[both]=metal[both]-seat[both]
    iy,ix=np.unravel_index(gap.argmin(),gap.shape)
    return dict(seat_samples=int(sampled.sum()),uncovered=int((sampled&~both).sum()),
                seat_in_front=int((gap<0).sum()),min_cover_mm=round(float(gap[iy,ix]),5),
                grid_at_min_mm=[float(left+ix*step),float(low+iy*step)])
views={'front':0,'detail':9,'match':20.5}
audit=dict(sha256=meta['sha256'],source='Temp/project.npz',pose='R',step_mm=step,
           rectangle_mm=[left,right,low,high],pitch_deg=views,origin_correction_mm=shift.tolist(),
           note='以 X 和投影高度为采样轴，中心 D=141、Z=1317 mm。自然垂臂，正面、胸扣特写、视频配准俯角。去除画面内旋转。沿每条采样线比较 Seat 和 Metal 最前表面，正值表示托架在扣面之后。检查不含其他衣物、丝带和独立垂尖，不能推算实体净距或任意视角下的穿插。',
           cases={})
for k in 'RR2 RC1 RC2 RC3 RD1 RD2 RD3'.split():
    parts={n:unproject(p[k+'_'+n])+shift for n in ['Metal','Seat']}
    assert abs(np.ptp(parts['Metal'][:,:,0])-128.216)<.01
    row={label:sample(parts,v) for label,v in views.items()}
    audit['cases'][k]=row
    print(k,[(a,r['min_cover_mm'],r['seat_in_front'],r['uncovered']) for a,r in row.items()])
target=D/'Audit/yoke.json'
buf=json.dumps(audit,ensure_ascii=False,indent=1).encode('utf8')
if args.verify:
    assert target.read_bytes()==buf,'Study differs from measured grid'
    print('VERIFIED',target.name)
elif not args.test:
    target.write_bytes(buf)
    print('SAVED',target.name)
