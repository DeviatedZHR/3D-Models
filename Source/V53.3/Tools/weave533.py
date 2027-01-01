"""V54 study: analytic toroidal yarn microgeometry in millimetres. Requires NumPy and OpenCV only."""
import hashlib,json
from pathlib import Path
import numpy as np
import cv2

ROOT=Path(__file__).resolve().parents[1]/'Weave'
SIZE=1024; AA=3; N=80; PERIOD=32.0
# Linear diffuse multipliers are stored at 0.5 scale for lossless multiplication.
PRESETS={
    'SnowSatin':dict(srgb='F5F1F6',thread='5-end warp satin, step 2, 4 over and 1 under',depth=.013,crimp=.0062,fiber=.00078,rough=.39,strength=.55),
    'CobaltTwill':dict(srgb='203775',thread='2/2 twill advancing one step per pick',depth=.018,crimp=.0080,fiber=.00105,rough=.52,strength=.70)}
tau=2*np.pi
def unit(a):
    return a/np.sqrt(np.maximum(np.sum(a*a,axis=-1,keepdims=True),1.e-20))
def lerp(a,b,t):
    return a+(b-a)*t
def curve(t):
    return t*t*(3.-2.*t)
def sample(u,v,name):
    # Input UV has V increasing up. Each yarn travels with a periodic drift in its transverse direction.
    conf=PRESETS[name];satin=name=='SnowSatin'
    x=u*N+.020*np.sin(tau*(4*v+u))+.009*np.sin(tau*(13*v-3*u))
    y=v*N+.017*np.sin(tau*(3*u-2*v))+.010*np.sin(tau*(11*u+v))
    i=np.floor(x).astype('i');j=np.floor(y).astype('i')
    fx=x-i;fy=y-j
    def loom(a,b):
        on=((a-2*b)%5!=0) if satin else ((a-b)%4<2)
        return np.where(on,1.,-1.)
    def cross(a,b,t):return lerp(a,b,curve(t))
    # Interpolate on the yarn axes. At each centre the two yarns pass on opposite sides.
    sign=cross(cross(loom(i,j),loom(i+1,j),fx),cross(loom(i,j+1),loom(i+1,j+1),fx),fy)
    c=conf['crimp']*sign
    arcx=.5+.5*np.cos(tau*fx);arcy=.5+.5*np.cos(tau*fy)
    # Filaments follow the fibres, with low-frequency twist, no unbounded noise.
    sx=tau*(3*x+4*v+.13*np.sin(tau*(2*u+v)))
    sy=tau*(3*y-3*u+.13*np.sin(tau*(2*v-u)))
    wx=.5+.35*np.cos(sx)+.15*np.cos(tau*(5*x-7*v))
    wy=.5+.35*np.cos(sy)+.15*np.cos(tau*(5*y+5*u))
    # Soft union of upper yarn surfaces and differentiable occlusion mask.
    warp=conf['depth']*arcx+c+conf['fiber']*(2*wx-1)
    weft=conf['depth']*arcy-c+conf['fiber']*(2*wy-1)
    blend=.15*conf['depth']
    both=np.sqrt((warp-weft)**2+blend**2)
    h=(warp+weft+both)*.5
    mask=.5+.5*(warp-weft)/both
    fiber=lerp(wy,wx,mask)
    # Slight strand-to-strand dye variation, independent of the physical normal.
    tintx=.58*np.sin(tau*(13*u+v))+.42*np.cos(tau*(27*u-2*v))
    tinty=.58*np.sin(tau*(9*v-u))+.42*np.cos(tau*(23*v+u))
    shade=lerp(tinty,tintx,mask)
    return h,mask,fiber,shade
def from_linear(lin):
    return np.where(lin<=.0031308,12.92*lin,1.055*np.maximum(lin,0.)**(1/2.4)-.055)
def write_image(name,tag,a):
    pixels=np.rint(np.clip(a,0.,1.)*65535).astype(np.uint16)
    if pixels.ndim==3:pixels=np.ascontiguousarray(pixels[:,:,::-1])
    ok,out=cv2.imencode('.png',pixels,[cv2.IMWRITE_PNG_COMPRESSION,5])
    assert ok
    file=ROOT/f'{name}_{tag}.png';file.write_bytes(out.tobytes())
    check=cv2.imdecode(np.frombuffer(file.read_bytes(),np.uint8),cv2.IMREAD_UNCHANGED)
    assert np.array_equal(pixels,check)
    result=dict(file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),space='sRGB' if tag=='BaseColor' else 'Non-Color',bits=16,channels=3 if a.ndim==3 else 1)
    if a.ndim==2:result.update(min=float(a.min()),max=float(a.max()),mean=float(a.mean()))
    return result
def generate(name):
    p=PRESETS[name];q=SIZE*AA
    # Box integral over 3 by 3 subpixel samples. Include halo for central derivatives across seams.
    vals=np.empty((SIZE,SIZE,7),'f')
    du=PERIOD/q
    u=(np.arange(-1,q+1,dtype='d')[None,:]+.5)/q
    low=1.;high=-1.
    for b in range(0,SIZE,32):
        n=min(32,SIZE-b)
        v=1.-(np.arange(b*AA-1,(b+n)*AA+1,dtype='d')[:,None]+.5)/q
        h,m,f,d=sample(u,v,name)
        x=(h[1:-1,2:]-h[1:-1,:-2])/(2*du)
        y=(h[:-2,1:-1]-h[2:,1:-1])/(2*du)
        a=unit(np.stack((-x,-y,np.ones_like(x)),axis=2))
        low=min(low,float(h.min()));high=max(high,float(h.max()))
        merged=np.dstack([a,*[field[1:-1,1:-1] for field in (h,m,f,d)]])
        vals[b:b+n]=merged.reshape(n,AA,SIZE,AA,7).mean((1,3))
    normal=unit(vals[:,:,:3])
    height,mask,fib,dye=[vals[:,:,i] for i in range(3,7)]
    avg=lambda x:x-x.mean()
    crest=avg(height)/p['depth']
    amplitude=.033 if name=='SnowSatin' else .060
    gain=1.+amplitude*(.90*crest+.20*avg(mask)+.43*avg(fib)+.36*avg(dye))
    base=np.asarray(list(bytes.fromhex(p['srgb'])),dtype='d')/255.
    linear=np.where(base<=.04045,base/12.92,((base+.055)/1.055)**2.4)
    rough=p['rough']-.066*avg(fib)-.038*crest-.021*avg(mask)+.008*avg(dye)
    images={'NormalGL':normal*.5+.5,'Roughness':rough,'Weave':mask,'Fiber':fib,
            'Variation':gain*.5,'BaseColor':from_linear(linear*gain[:,:,None])}
    assert all(np.isfinite(a).all() and a.min()>=0 and a.max()<=1 for a in images.values())
    files={tag:write_image(name,tag,a)for tag,a in images.items()}
    uu=np.linspace(0,1,379)[None,:];vv=np.linspace(0,1,13)[:,None]
    field=sample(uu,vv,name)
    err=max(float(np.max(abs(a-b)))for dx,dy in ((0,1),(1,0))for a,b in zip(field,sample(uu+dx,vv+dy,name)))
    encoded=np.rint(images['NormalGL']*65535)/65535*2.-1.
    nerr=float(abs(np.linalg.norm(encoded,axis=2)-1.).max())
    checks=dict(periodic_max_error=err,normal_length_max_error=nerr,normal_z_min=float(normal[:,:,2].min()),
       peak_to_peak_microns=(high-low)*1000.,max_srgb_clamp=float(np.maximum(0.,images['BaseColor'].max()-1.)))
    assert err<1.e-8 and nerr<.00004 and checks['normal_z_min']>.80
    print(name,checks,flush=True)
    return dict(parameters=p,base_linear_rgb=linear.tolist(),checks=checks,maps=files)
def main():
    ROOT.mkdir(exist_ok=True)
    rec=dict(stage='V54 cloth study / standalone, not applied to the character',size_px=SIZE,tile_mm=PERIOD,yarns_per_axis=N,pitch_mm=PERIOD/N,subpixel_grid=[AA,AA],
        sampling='UV mapped in metres divided by 0.032 per repeat. Repeat / linear interpolation. U right, V up. Use the same UV set for Normal Map tangent generation.',
        units='depth, crimp and fiber in mm. strength is the recommended Blender Normal Map strength. rough is linear roughness.',
        color='BaseColor is sRGB. Other images are linear Non-Color. For overlay preserve old color and multiply it by 2 * Variation in linear space instead of using BaseColor. Avoid applying both gains.',
        normal='Tangent space OpenGL +Y. Feed NormalGL to a Blender Tangent Normal Map. For a DirectX target invert green once.',
        masks='Weave indicates warp coverage (white = warp crossing on top along V). Fiber indicates yarn filament glints (white = local bright strand). Roughness already incorporates a subdued version of both.',
        sets={k:generate(k)for k in PRESETS})
    (ROOT/'weave533.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
if __name__=='__main__':main()
