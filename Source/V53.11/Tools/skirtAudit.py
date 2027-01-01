"""Compare Y1 and the two independently tested drape variants.
Run in the project Python environment after Blender skirtTest.py.
"""
from pathlib import Path
import sys,json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'V53.5/Tools'))
import kit535 as k
U=ROOT/'Temp'
C=np.load(ROOT.parent/'V53.10/Temp/poseX.npz')['joints'][160,[10,19]].mean(0)
def at(mesh,name):
    return mesh['160'+name+'v']-C,mesh['160'+name+'t']
def vertical(mesh,name,x,y):
    p,t=at(mesh,name)
    a,b,d=p[t].transpose(1,0,2)
    b=b-a
    d=d-a
    det=b[:,0]*d[:,1]-d[:,0]*b[:,1]
    det[abs(det)<1e-9]=np.nan
    u=((x-a[:,0])*d[:,1]-(y-a[:,1])*d[:,0])/det
    v=((y-a[:,1])*b[:,0]-(x-a[:,0])*b[:,1])/det
    z=a[:,2]+u*b[:,2]+v*d[:,2]
    return z[(u>=0)&(v>=0)&(u+v<=1)&(z<195)]
def gap(mesh,x,y):
    body=np.concatenate([vertical(mesh,n,x,y)for n in ('0972','0973')])
    top=vertical(mesh,'Dress',x,y)
    if len(top) and len(body):return round(float(np.min(top)-np.max(body)),2)
def strain(mesh):
    p,t=at(mesh,'Dress')
    idx=k.lab=='Dress'
    orig=np.load(ROOT.parent/'V53.10/Temp/X1.npy',mmap_mode='r')[0,:len(k.v)][idx]
    e=k.edges(t)
    length=lambda v:np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
    stand=length(orig)
    use=stand>1.
    ratio=length(p)[use]/stand[use]
    return {'ratios':np.round(np.percentile(ratio,[50,95,99.5,100]),4).tolist(),'tested_edges':int(sum(use)),'edges_over_2x':int(sum(ratio>2))}
def stats(mesh):
    return dict(front_gap_mm={str(x):[gap(mesh,x,-d)for d in sample]for x in (-110,-76,76,110)},
        dress_stretch_vs_stand=strain(mesh),
        hem_min_z_mm={n:round(float((at(mesh,n)[0][:,2]+C[2]).min()),3)for n in ('Dress','0940','Cascade')},
        skirt_within_5_mm_seat_vertices=sum(abs(mesh['160Dressv'][:,2]-515)<5).item())
if __name__=='__main__':
    sample=[160,180,200,240,300,350]
    out=dict(frame=160,hip_center_mm=np.round(C.astype(float),4).tolist(),seat_plane_z_mm=515,
        sampling='x at hip offset in mm. Vertical gap from top of shorts or body to underside of the front dress.',
        front_distances_mm=sample,dress_stretch_levels=[50,95,99.5,100],
        stretch_note='Compare same edge at F160 and F0. Edges shorter than 1 mm in the rest frame are excluded.')
    for title,file,log in [('Y1','skirtorig','skirtRef'),('A','skirtt19','skirtT19'),('B','skirtskirt24','skirtT24all')]:
        values=stats(np.load(U/(file+'.npz')))
        flags,m=json.loads((U/(file+'.json')).read_text('utf8'))
        values['test_log']=log+'.log'
        assert 'ISSUECOUNT '+str(len(flags)) in (U/(log+'.log')).read_text('utf8')
        values['tested_frame_count']=25 if title=='Y1'else 172
        values['flagged_frames']=len(flags)
        values['rearward_projection_mm_at_left_hip_x_and_z_plus33.5']={n:round(m['160'][n][0][0],2)for n in ('0972','0973','Dress','0940')}
        out[title]=values
    (ROOT/'Audit/skirtChecks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
    print(json.dumps(out))

