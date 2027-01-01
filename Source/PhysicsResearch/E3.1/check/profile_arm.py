"""Independent full 24 Hz speed profiles. Remove shoulder translation separately."""
from compare import P,read,write
import os,json,hashlib
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from numpy.linalg import norm
ROOT=P.parents[2]
def sha(f):
    with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def distance(v):return norm(v,axis=-1)
def run(target):
    refs={};rows=[];stats=[]
    for k in ['seat','rise']:
        f=ROOT/f'V49/Motion/Clips/{k}.bin'
        h=refs[f.relative_to(ROOT).as_posix()]=sha(f)
        z=json.loads((P.parent/'baseline'/f'{k}.json').read_bytes())
        assert z['ok'] and z['refs'][f.relative_to(ROOT).as_posix()]==h
        native=np.fromfile(f,'<f4').reshape(-1,156,7)
        orig={}
        for stage in ['A','C','C1']:
            if stage=='A':a=native
            else:
                f=P.parent/f'pack/{k}_{stage}.npz'
                h=refs[f.relative_to(ROOT).as_posix()]=sha(f)
                assert h==json.loads(f.with_suffix('.json').read_bytes())['sha']
                with np.load(f)as p:
                    a=p['anim']
                    assert np.array_equal(native,p['anim_orig'])
            for s,label in enumerate('LR'):
                arm=a[:,np.array([37,39,41])+s*27,4:].astype(float)*1000
                shoulder,E,W=arm.transpose(1,0,2)
                vectors=dict(shoulder=shoulder,elbow=E,wrist=W,elbow_minus_shoulder=E-shoulder,wrist_minus_shoulder=W-shoulder)
                speed={n:distance(np.diff(x,axis=0))*24 for n,x in vectors.items()}
                if stage=='A':orig[s]=speed
                for i in range(len(a)-1):
                    rows.append(dict(clip=k,stage=stage,side=label,from_frame=i+1,to_frame=i+2,**{n+'_mm_s':v[i]for n,v in speed.items()}))
                for lo,hi in ([(1,len(a)),(1,25),(9,17)] if k=='rise'else[(1,len(a)),(15,23),(60,68),(113,121)]):
                    for n,x in speed.items():
                        v=x[lo-1:hi-1];w=orig[s][n][lo-1:hi-1]
                        stats.append(dict(clip=k,stage=stage,side=label,lo=lo,hi=hi,metric=n,peak_mm_s=v.max(),peak_frame=v.argmax()+lo,
                            delta_peak=int(v.argmax())-int(w.argmax()),path_mm=v.sum()/24,path_ratio=v.sum()/w.sum(),
                            rms_error_mm_s=np.sqrt(np.mean((v-w)**2)),peak_abs_error_mm_s=max(abs(v-w)),peak_error_frame=abs(v-w).argmax()+lo,
                            corr=np.corrcoef(v,w)[0,1]if v.std()>1.e-8 and w.std()>1.e-8 else ''))
    write(target/'speeds.csv',rows);write(target/'speed_summary.csv',stats)
    refs['check/profile_arm.py']=sha(P/'profile_arm.py')
    with (target/'profile_sources.json').open('x',encoding='utf-8')as fp:json.dump(refs,fp,indent=1)
if __name__=='__main__':run(P/'summary')

