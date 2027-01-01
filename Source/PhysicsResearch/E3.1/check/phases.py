"""Full-length motion intervals inferred upstream, plus the fixed prior E3 windows."""
from pathlib import Path
from compare import P,read,write,nums
import json,csv,hashlib,itertools,argparse,statistics

def segment(clip,st,side,r,p,phase,scope,phase_index):
    lo=int(p[0]['frame']);hi=int(p[-1]['frame'])
    assert len(r)==len(p)==hi-lo+1
    assert all(int(x['frame'])==int(y['frame'])==lo+i and x['side']==y['side']==side for i,(x,y)in enumerate(zip(r,p)))
    values=nums(r[:-1],'tangentStep_mm')
    fixed=[v for v,x in zip(values,r) if int(x['pairMask'])]
    gap=nums(r,'clearance_mm')
    ff=nums(r,'forearm_depth_mm')
    band=nums(r,'wrist_band_depth_mm')
    prox=nums(r,'unsigned_wrist_weight_min_mm')
    src=nums(p,'source_radial_mm');dt=nums(p,'source_step_smoothed_mm')
    wr=nums(r,'targetWristToAxis_mm');palm=nums(r,'targetPalmToAxis_mm')
    other=[int(x['other_bone']) if float(x['unsigned_other_min_mm'])<float(x['unsigned_wrist_weight_min_mm']) else 41+27*(side=='R') for x in r]
    # Sliding is measured even if the hand has no geometric proximity. Separately
    # count observations with both endpoints near the surface and outside.
    close=[0<=v<=2 for v in gap]
    palmclose=[v>=0 and u<=2 for v,u in zip(gap,prox)]
    adjacent=[v for i,v in enumerate(values) if palmclose[i] and palmclose[i+1]]
    def mean(v):return statistics.mean(v)if v else ''
    return dict(clip=clip,stage=st,side=side,scope=scope,phase=phase,interval=phase_index,lo=lo,hi=hi,frames=len(r),
        source_r0=src[0],source_r1=src[-1],source_dr=src[-1]-src[0],source_r_med=statistics.median(src),source_smoothed_step_med=statistics.median(dt),
        wrist_r0=wr[0],wrist_r1=wr[-1],palm_r0=palm[0],palm_r1=palm[-1],palm_dr=palm[-1]-palm[0],
        hand_min_signed=min(gap),hand_max_signed=max(gap),hand_gt2=sum(v<-2 for v in gap),hand_gt0=sum(v<0 for v in gap),hand_within2=sum(close),
        forearm_max=max(ff),band_max=max(band),palm_near2=sum(palmclose),palm_unsigned_med=statistics.median(prox),palm_unsigned_max=max(prox),
        all_pairs=len(values),all_sum=sum(values),all_mean=mean(values),all_peak=max(values,default=''),
        mask_pairs=len(fixed),mask_sum=sum(fixed),mask_mean=mean(fixed),
        palm_near_pairs=len(adjacent),palm_near_sum=sum(adjacent),palm_near_mean=mean(adjacent),
        nearest_bone_switches=sum(u!=v for u,v in zip(other,other[1:])),
        next_transition_step=r[-1]['tangentStep_mm'] if scope=='automatic' else '')
def run(target,stages):
    files={};rows=[]
    def load(f):
        files[f.relative_to(P.parent).as_posix()]=hashlib.sha256(f.read_bytes()).hexdigest()
        return read(f)
    for clip,n in [('seat',125),('rise',181)]:
        src=load(P.parent/'seeds'/(clip+'.csv'))
        windows=[(9,17)]if clip=='rise'else[(15,23),(60,68),(113,121)]
        for st in stages:
            hands=load(P/(clip+'_'+st)/'hands.csv')
            for side in 'LR':
                p=[x for x in src if x['side']==side]
                r=[x for x in hands if x['side']==side]
                assert len(p)==len(r)==n
                own=[]
                for i,(phase,group) in enumerate(itertools.groupby(p,key=lambda x:x['phase']),1):
                    grp=list(group);lo=int(grp[0]['frame']);hi=int(grp[-1]['frame'])
                    own.append(segment(clip,st,side,r[lo-1:hi],grp,phase,'automatic',i))
                assert sum(q['all_pairs'] for q in own)+len(own)-1==n-1
                assert abs(sum(nums(r[:-1],'tangentStep_mm'))-sum(q['all_sum']+float(q['next_transition_step']or 0.)for q in own))<1e-6
                rows.extend(own)
                for i,(lo,hi) in enumerate(windows,1):
                    phase='avoid' if clip=='rise' or lo==15 else 'free' if side=='L' else 'support' if lo==60 else 'slide'
                    rows.append(segment(clip,st,side,r[lo-1:hi],p[lo-1:hi],phase,'E3_window',i))
    assert target.is_dir()
    write(target/'phases.csv',rows)
    files['check/phases.py']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    files['check/compare.py']=hashlib.sha256((P/'compare.py').read_bytes()).hexdigest()
    with (target/'phase_sources.json').open('x',encoding='utf8')as f:json.dump(files,f,indent=1)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--out',default='summary')
    a.add_argument('--stages',nargs='+',choices=['A','C','C1'],default=['A','C','C1'])
    q=a.parse_args()
    d=P/q.out
    if d.resolve().parent!=P:raise RuntimeError('Output outside check')
    run(d,q.stages)

