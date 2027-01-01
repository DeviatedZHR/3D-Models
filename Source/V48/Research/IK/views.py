"""Diagnostic orthographic render of the two contact states. Geometry is depth-tested in mm."""
from solve import *
import io,base64
from PIL import Image
@njit(cache=True,nogil=True)
def render(v,t,tag,C,R,size,colors):
    uv=np.empty_like(v)
    origin=.5*(size-1)
    out=np.full((2*size,size,3),244,np.uint8)
    depth=np.full((2*size,size),-1.e6)
    for j in range(len(v)):
        for l in range(3):
            val=0.
            for i in range(3):
                val+=(v[j,i]-C[i])*R[l,i]
            uv[j,l]=val if l==2 else origin+val*size/244.
    for i in range(len(t)):
        a,b,c=t[i]
        ax,ay,az=uv[a];bx,by,bz=uv[b];cx,cy,cz=uv[c]
        lo=max(0,int(np.ceil(min(ax,bx,cx))));hi=min(size-1,int(np.floor(max(ax,bx,cx))))
        if lo>hi:continue
        bottom=max(0,int(np.ceil(min(ay,by,cy))));top=min(size-1,int(np.floor(max(ay,by,cy))))
        if bottom>top:continue
        dx,dy,dz=bx-ax,by-ay,bz-az
        ex,ey,ez=cx-ax,cy-ay,cz-az
        det=dx*ey-dy*ex
        if abs(det)<1.e-10:continue
        nx=dy*ez-dz*ey;ny=dz*ex-dx*ez
        sign=-1. if det<0 else 1.
        lit=sign*(-.32*nx-.51*ny+.8*det)/np.sqrt(nx*nx+ny*ny+det*det)
        k=tag[i]
        r,g,b0=colors[k]*(.62+.40*max(0.,lit))
        for y in range(bottom,top+1):
            for x in range(lo,hi+1):
                u=((x-ax)*ey-(y-ay)*ex)/det
                if u<0 or u>1:continue
                w=((y-ay)*dx-(x-ax)*dy)/det
                if w<0 or w+u>1:continue
                z=az+u*dz+w*ez
                for n in range(0 if k<=2 else 1,2):
                    o=y+n*size
                    if z>depth[o,x]:
                        depth[o,x]=z
                        out[o,x,0]=r;out[o,x,1]=g;out[o,x,2]=b0
    return out

def run():
    start=time.perf_counter();p=Q/'Anatomy'
    z=motion.model.load()
    raw,_,tracks,source,_=motion.get_motion(z,motion.clips()['seat'])
    audit=np.load(P/'audit.npz');mod=audit['mod']
    assert np.array_equal(raw,audit['raw'])
    assert all(json.loads((P/'source.json').read_text('utf8'))['source'][k]==v for k,v in source.items())
    q,meshes,ranges=scan.surfaces(p)
    D=scan.deltas(p,'seat',ranges,len(raw))
    extra=np.load(P/'seat-ik-body.npz')
    D1={k:(extra[k+'_idx']+o.start,extra[k])for k,o in ranges.items()}
    mm=[scan.matrices(x)for x in (raw,mod)]
    old=z['collision'][0]
    ids=z['obj'][old[:,0]]
    keep=~np.isin(ids,motion.removed)
    T=np.vstack((old[keep],q[3]+len(z['p']))).astype('i')
    names=np.r_[ids[keep],layers.make_tags(z,q)]
    tags=np.full(len(T),8,'i')
    tags[np.isin(names,[1559,1800,1849])]=0
    tags[np.isin(names,[844,848])]=1
    tags[names==849]=2
    tags[names==850]=3
    tags[np.isin(names,[940,944])]=4
    tags[np.isin(names,[938,939,941,942])]=5
    tags[names==946]=6
    tags[np.isin(names,[951,952,953])]=7
    colors=np.array([[94,144,160],[254,157,84],[65,194,165],[95,73,134],[62,111,177],[83,143,218],[234,245,249],[223,168,79],[122,143,160]],'d')
    # Follow a fixed camera in pelvis space. Use the main wrist, never chase the displaced one.
    def one(i):
        a=raw[i,:,4:].astype(float)*1000
        R=a[101]-a[109];R[2]=0;R=unit(R)
        Z=np.array([0.,0.,1.]);F=np.cross(R,Z)
        rr=[]
        for sig in (1,-1):
            h=np.radians(39*sig);v=np.radians(19)
            f=F*np.cos(h)+R*np.sin(h)
            rr.append(np.stack((R*np.cos(h)-F*np.sin(h),f*np.sin(v)-Z*np.cos(v),f*np.cos(v)+Z*np.sin(v))))
        images=[[],[]]
        for mode in range(2):
            m=mm[mode][i]
            b=scan.shape(skin(q[0],q[1],q[2],m),D if mode==0 else D1,i)
            v=skin(z['p'],z['ids'],z['w'],m)
            motion.model.apply(v,tracks.get(i,[]))
            x=np.vstack((v,b))
            for s in range(2):
                C=.15*a[41+27*s]+.85*a[45+27*s]
                images[s].append(render(x,T,tags,C,rr[s],248,colors))
        encoded=[]
        for s in range(2):
            buf=io.BytesIO()
            Image.fromarray(np.concatenate(images[s],axis=1)).save(buf,'WebP',method=2,quality=89)
            encoded.append(base64.b64encode(buf.getvalue()).decode('ascii'))
        return encoded
    shots=[one(0)]
    with ThreadPoolExecutor(max_workers=4)as pool:
        shots.extend(pool.map(one,range(1,len(raw))))
    print('rendered',round(time.perf_counter()-start,2),flush=True)
    data=dict(images=shots,w=norm(mod[:,[41,68],4:].astype(float)-raw[:,[41,68],4:],axis=-1).tolist(),leg=audit['values'][:,:,0,3].tolist(),cloth=audit['values'][:,:,2,4].tolist())
    path=P.parent/'Scratch'/'views.json'
    path.write_text(json.dumps(data,separators=(',',':')),'utf8')
    if (P/'views.in').exists():publish()
def publish():
    text=(P/'views.in').read_text('utf8')
    data=(P.parent/'Scratch'/'views.json').read_text('utf8')
    (P/'腕部接触试验.html').write_text(text.replace('__DATA__',data),'utf8')
if __name__=='__main__':
    if '--page' in sys.argv:publish()
    else:run()

