"""V51.2. Build static fittings from immutable D1 coordinates. All modelling distances use mm."""
from pathlib import Path
import sys, numpy as np, json, hashlib, shutil
sys.dont_write_bytecode=True
d=Path(__file__).resolve().parents[1]; root=d.parent; old=root/'V51.1'; out=d/'Temp'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=old/'Temp/fit-1.npz'
assert sha(src)=='612929681ede8987b0957e24dd8978e031b3dfabef7fa1b3b7f9bd72f954e33f'
with np.load(src) as f: orig={int(k[-4:]):f[k].astype(float)*1000 for k in f.files}
with np.load(old/'Temp/tri.npz') as f: tri={int(k):f[k] for k in f.files if k.isnumeric()}
with np.load(old/'Body/body-D.npz') as f: body={k:f[k] for k in f.files}
assert np.array_equal((orig[972]*.001).astype('f'),body['pos'])
regions=np.load(root/'V51/Audit/game-rest.npz')['r']
planes=np.load(root/'V50.1/Blender/bridge.npz')
design={'D1':(0.,0.),'E1':(0.,12.),'E2':(10.,15.),'E3':(20.,20.)}
def smooth(z,a,b):
    t=np.clip((z-a)/(b-a),0,1)
    return t*t*(3-2*t)
def anatomy(z):
    # Taper to rest above the knee and under the ribcage. Preserve the pelvic cross-section.
    return smooth(z,599.,902.)*smooth(z,1250.,1024.)
def eased(z,a,b,edge=.16):
    s=np.clip((z-a)/(b-a),0,1)
    t=np.minimum(s,1-s)
    u=np.where(t<edge, t*t/(2*edge), t-edge/2)/(1-edge)
    return np.where(s<=.5,u,1-u)
def jacket(z,hip):
    # Fixed lower skirt and upper edge. Move the flare and the waist as one band.
    return (smooth(z,1004.,1084.) if hip==0 else smooth(z,928.,1053.))*eased(z,1237.,1178.)
def model(hip,waist):
    fit={}
    for i,p in orig.items():
        q=p.copy();x,y,z=p.T
        if i in (972,973,975):
            weight=anatomy(z)
            if i==972:weight*=np.isin(regions,[2,3,10,11])
            q[:,2]-=hip*weight
        if i in (940,944,946):
            q[:,2]-=waist*jacket(z,hip)
        if i in (952,953) or 1<=i<=8 or 610<=i<=843:
            q[:,2]-=waist
        fit[i]=(q*.001).astype('<f4')
    return fit
def measure(k,q,hip,w):
    pos=q[972];guide=body['guide_mm'].astype(float).copy()
    # Shape landmarks only. The source rest rig and bones stay unchanged.
    ids=[1,2,3,101,102,109,110,123];guide[ids,2]-=hip*anatomy(guide[ids,2])
    for j in [124,125,126,127]:guide[j,2]-=w
    data={n:body[n] for n in ('faces','source_bone_ids','source_weights')}
    ref=body['pos'];data.update(pos=pos,guide_mm=guide,delta_from_D1=pos-ref)
    np.savez_compressed(d/'Body'/f'body-{k}.npz',**data)
    assert np.array_equal(pos[:,:2],ref[:,:2])
    def equal(a,b):return np.array_equal(a,b)
    changes={}; flip={};distorts={};fix={}
    for i,p in orig.items():
        r=q[i].astype(float)*1000
        if equal(p,r):continue
        assert equal(p[:,:2],r[:,:2])
        t=tri[i]
        def cross(u):
            a,b,c=u[t].transpose(1,0,2);return np.cross(b-a,c-a)
        a,b=cross(p),cross(r)
        turns=np.sum(a*b,axis=1)
        ln=np.linalg.norm(a,axis=1)
        if (turns<0).any():flip[i]=[int((turns<0).sum()),float(ln[turns<0].max()/2)]
        changes[i]=[int(np.sum(p[:,2]!=r[:,2])),round(float((p-r)[:,2].max()),4)]
        if i in (952,953) or 1<=i<=8 or 610<=i<=843:
            fix[i]=float(abs(p[:,2]-r[:,2]-w).max())
        if i in (940,944,946,972,973,975):
            s=ln>1e-4
            distorts[i]=np.percentile(np.linalg.norm(b[s],axis=1)/ln[s],[0,1,50,99,100]).round(5).tolist()
    assert max(fix.values(),default=0)<.0002
    assert all(np.all(np.isfinite(x))for x in q.values())
    assert all(i in (940,944,946,952,953,972,973,975) or 1<=i<=8 or 610<=i<=843 for i in changes)
    assert all(np.array_equal(q[i][orig[i][:,2]<=928],(orig[i][orig[i][:,2]<=928]*.001).astype('f')) for i in (940,944,946))
    assert all(np.array_equal(q[i][j],q[m][n])for i,j,m,n in planes['joined'])
    for a in [974,975]:assert all(np.array_equal(q[a][j],q[m][n])for j,m,n in planes['anchors'+str(a)])
    sh,h,kn,an=guide[[37,101,103,105],2]
    if k in ('D1','E1'):assert equal(pos,ref)
    assert abs(guide[101,2]-(body['guide_mm'][101,2]-hip))<1.e-4
    return dict(hip_down=hip,coat_waist_down=w,landmarks_mm=[sh,h,kn,an],shoulder_to_hip_mm=sh-h,hip_to_ankle_mm=h-an,leg_pct=100*(h-an)/(sh-an),co_moved_count_and_dz_mm=changes,turned_faces_and_max_original_mm2=flip,area_ratio_percentiles=distorts,rigid_translation_error_mm=max(fix.values(),default=0),sha256=sha(out/f'fit-{k}.npz'))
if __name__=='__main__':
    results={}
    for k,(hip,w) in design.items():
        q=model(hip,w)
        dest=out/f'fit-{k}.npz'
        if k=='D1':
            if not dest.exists(): shutil.copyfile(src,dest)
            assert sha(dest)==sha(src)
        else:np.savez_compressed(dest,**{f'Game_{i:04d}':p for i,p in q.items()})
        with np.load(dest) as f: assert all(np.array_equal(f[f'Game_{i:04d}'],p)for i,p in q.items())
        r=results[k]=measure(k,q,hip,w)
        print(k,round(r['leg_pct'],4),'pct',len(r['co_moved_count_and_dz_mm']),'changed meshes',r['turned_faces_and_max_original_mm2'],r['area_ratio_percentiles'])
    (d/'Audit/design.json').write_text(json.dumps(results,indent=1),'utf8')

