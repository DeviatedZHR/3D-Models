"""Verify visibility of unmasked bare feet in the fitted shoe and sock shell."""
from pathlib import Path
import sys,json,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from kit535 import *
from numba import njit
@njit(cache=False)
def depth(pts,tri,w,h):
    z=np.full((h,w),-1.e9,np.float32)
    for ids in tri:
        a,b,c=pts[ids[0]],pts[ids[1]],pts[ids[2]]
        ax,ay=a[0],a[1]
        bx,by=b[0]-ax,b[1]-ay
        cx,cy=c[0]-ax,c[1]-ay
        det=bx*cy-by*cx
        if abs(det)<1.e-8:continue
        low_x=max(0,int(np.ceil(min(ax,b[0],c[0]))))
        hi_x=min(w-1,int(np.floor(max(ax,b[0],c[0]))))
        low_y=max(0,int(np.ceil(min(ay,b[1],c[1]))))
        hi_y=min(h-1,int(np.floor(max(ay,b[1],c[1]))))
        for i in range(low_y,hi_y+1):
            for j in range(low_x,hi_x+1):
                q=((j-ax)*cy-(i-ay)*cx)/det
                r=((i-ay)*bx-(j-ax)*by)/det
                if q<0 or r<0 or q+r>1:continue
                d=a[2]*(1-q-r)+b[2]*q+c[2]*r
                z[i,j]=max(z[i,j],d)
    return z
def project(p,a,b):
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
    cb,sb=np.cos(np.radians(b)),np.sin(np.radians(b))
    mat=np.array([[c,s,0],[sb*s,-sb*c,-cb],[cb*s,-cb*c,sb]])
    q=(p-[0,-45,75])@mat.T
    q[:,:2]=q[:,:2]*2.4+[480,420]
    return q
p=body()
f=F[np.isin(fl,(sock+' '+shoe).split())]
bare=T[p[T,2].max(1)<155]
d=np.load(U/'socks.npy')
assert np.isfinite(d).all()
w=v+d
masked=bare[p[bare,2].max(1)>=105]
visible=[]
protected=[]
for b in [-30,0,30]:
    for a in range(0,360,15):
        skin=depth(project(p,a,b),bare,960,840)
        cover=depth(project(w,a,b),f,960,840)
        exposed=(skin>cover+.01)&(skin>-1.e8)
        skin2=depth(project(p,a,b),masked,960,840)
        protected.append(int(((skin2>cover+.01)&(skin2>-1.e8)).sum()))
        visible.append([a,b,int(exposed.sum())])
print('uncovered', [r for r in visible if r[2]],'max',np.max(visible,axis=0))
dst=A/'socks535.json'
rows=json.loads(dst.read_text(encoding='utf8'))
assert rows['array_sha256']==hashlib.sha256(d.tobytes()).hexdigest()
rows['foot_visibility']=dict(method='Orthographic depth comparison at 2.4 px per mm, 960x840. Unmasked skin triangles entirely below Z=155 vs full footwear and both stockings, F0. Azimuth 0–345 by 15 degrees, elevations -30,0,30 degrees.',views=len(visible),views_with_exposed_pixels=sum(r[2]>0 for r in visible),maximum_exposed_pixels=max(r[2] for r in visible))
rows['foot_visibility']['simulated_mask_max_vertex_z_lt_105mm']=dict(n_masked_faces=int(len(bare)-len(masked)),views_with_exposed_pixels=sum(n>0 for n in protected),maximum_exposed_pixels=max(protected))
print('mask',rows['foot_visibility']['simulated_mask_max_vertex_z_lt_105mm'])
rows['parts']={}
for label in (sock+' '+shoe).split():
    tri=F[fl==label]
    e=edges(tri)
    ext=lens(w[e[:,1]]-w[e[:,0]])/np.maximum(1.e-8,lens(v[e[:,1]]-v[e[:,0]]))
    def n(p):return unit(np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]]))
    rows['parts'][label]=dict(reversed_normals=int(((n(v)*n(w)).sum(1)<0).sum()),edge_ratio_min_median_max=np.percentile(ext,[0,50,100]).tolist(),max_displacement_mm=float(np.max(lens(d[lab==label]))))
dst.write_text(json.dumps(rows,indent=2),encoding='utf8')

