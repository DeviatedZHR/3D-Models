"""Aggregate E3 by independent shot and by side. Requires the readback CSVs."""
from pathlib import Path
import sys,os,json,csv,argparse,hashlib
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from numpy.linalg import norm
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(f,rows):
    with f.open('x',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def vector(rows,key):
    return np.array([float(r[key])for r in rows if r[key]!=''])
def peak(r):return float(np.max(r))
def rms(r):return float(np.sqrt(np.mean(r*r)))
def corr(a,b):return np.corrcoef(a,b)[0,1] if min(np.std(a),np.std(b))>1.e-8 else ''
def phase(k,c,s):
    if k=='rise' or c==19:return 'avoid'
    if s=='L':return 'free'
    if c==64:return 'support?'
    return 'slide/release?'
def elbow(a,i):
    p=a[:,:,4:].astype(float)
    upper=p[:,i+1]-p[:,i-1]
    fore=p[:,i+3]-p[:,i+1]
    cos=(upper*fore).sum(1)/(norm(upper,axis=-1)*norm(fore,axis=-1))
    return np.degrees(np.arccos(np.clip(cos,-1,1)))
def fid(folder):
    rig=json.loads((P.parents[2]/'V49/Rig/rig156.json').read_bytes())
    rows=[]
    for k in ('seat','wrist','rise'):
        data=np.load(folder/(k+'.npz'),allow_pickle=False)
        for center in ([13] if k=='rise' else [19,64,117]):
            win=np.abs(data['frames']-center)<=4
            fr=data['frames'][win];a=data['anim_orig'][win];b=data['anim'][win]
            assert np.array_equal(fr,np.arange(center-4,center+5))
            for side,i in zip('LR',(38,65)):
                meta=dict(clip=k,center=center,side=side,hypothesis=phase(k,center,side))
                for label,j in [('elbow',i+1),('wrist',i+3)]:
                    A,B=[x[:,j,4:].astype(float)*1000 for x in (a,b)]
                    sa,sb=(norm(np.diff(u,axis=0),axis=1)*24 for u in (A,B))
                    q=norm(B-A,axis=1)
                    m={k0:float(v) for k0,v in dict(peak_offset_mm=peak(q),rms_offset_mm=rms(q),
                        path_A_mm=sa.sum()/24,path_B_mm=sb.sum()/24,span_A_mm=norm(np.ptp(A,axis=0)),span_B_mm=norm(np.ptp(B,axis=0)),
                        speed_peak_A_mm_s=peak(sa),speed_peak_B_mm_s=peak(sb),speed_peak_delta_f=sb.argmax()-sa.argmax(),
                        speed_peak_frame_A=fr[sa.argmax()],speed_peak_frame_B=fr[sb.argmax()],rms_velocity_error_mm_s=rms(norm(np.diff(B-A,axis=0),axis=1)*24)).items()}
                    m['speed_corr']=corr(sa,sb)
                    meta.update({label+'_'+u:v for u,v in m.items()})
                fa,fb=elbow(a,i),elbow(b,i)
                meta.update(flex_min_A_deg=min(fa),flex_max_A_deg=max(fa),flex_min_B_deg=min(fb),flex_max_B_deg=max(fb),flex_peak_error_deg=max(abs(fa-fb)))
                for name,j in [('clavicle',i-2),('upper',i-1),('forearm',i+1),('wrist',i+3)]:
                    ra,rb=(Rotation.from_quat(x[:,j,:4]) for x in (a,b))
                    mag=np.degrees((rb*ra.inv()).magnitude())
                    meta[name+'_world_change_deg']=peak(mag)
                    pa,pb=(Rotation.from_quat(x[:,rig[j]["parent"],:4]) for x in (a,b))
                    delta=(pb.inv()*rb)*(pa.inv()*ra).inv()
                    meta[name+'_parent_change_deg']=peak(np.degrees(delta.magnitude()))
                rows.append(meta)
    return rows
def aggregate(folder,source):
    hands,hs,ri,ss=[read(source/(k+'.csv'))for k in ['hands','hand_summary','risk','seams']]
    stages=['E0','A','B']
    totals=[];groups=[]
    for clip,center in [('all',None),('seat',None),('wrist',None),('rise',None),*[(k,c)for k in ['seat','wrist']for c in [19,64,117]],('rise',13)]:
        def pick(rows,st):
            return [r for r in rows if r['stage']==st and (clip=='all' or r['clip']==clip) and (center==None or int(r['center'])==center)]
        for st in stages:
            h,r,s,sub=[pick(z,st) for z in [hands,ri,ss,hs]]
            orig=pick(ri,'A')
            assert [(z['clip'],z['frame'])for z in r]==[(z['clip'],z['frame'])for z in orig]
            assert len(h)==2*len(r) and len(s)==len(r)
            same=[v for v in h if int(v['pairMask'])]
            deep=[(v['clip'],v['frame'])for v in h if float(v['depth_mm'])>2]
            x=vector(h,'depth_mm');sl=vector(same,'tangentStep_mm')
            key=dict(clip=clip,center=center or '',stage=st,frames=len(r))
            t=dict(**key,sideframes=len(h),inside_gt0_sideframes=int((x>0).sum()),inside_gt2_sideframes=int((x>2).sum()),
                inside_gt2_frames=len(set(deep)),inside_gt2_L=sum(r['side']=='L'and float(r['depth_mm'])>2 for r in h),
                inside_gt2_R=sum(r['side']=='R'and float(r['depth_mm'])>2 for r in h),peak_depth_mm=peak(x),mean_depth_mm=x.mean(),
                p95_depth_mm=np.percentile(x,95),longest_gt2=int(peak(vector(sub,'longest_gt2'))),
                lower_self_sideframes=int(sum(float(v['lower_self_pairs'])>0 for v in h)),
                slip_pairs=len(sl),slip_mean_mm=sl.mean(),slip_p95_mm=np.percentile(sl,95),slip_max_mm=peak(sl),slip_sum_mm=sl.sum(),
                deviates_mm=peak(vector(h,'input_offset_mm')),deviates_rms_mm=rms(vector(h,'input_offset_mm')),
                vs_seat_or_rise_mm=peak(vector(h,'deviation_mm')),max_correction_step_mm=peak(vector(h,'input_step_mm')),
                max_correction_d2_mm=peak(vector(h,'input_acc_mm')),max_wrist_speed_mm_s=peak(vector(h,'speed_mm_s')),
                max_wrist_accel_mm_s2=peak(vector(h,'accel_mm_s2')),arm_length_err_mm=peak(vector(h,'parent_length_err_mm')))
            for a in ['938_943','939_943','943_940','943_937']:
                v=vector(s,'max_'+a)
                t['seam_'+a+'_peak_mm']=peak(v);t['seam_'+a+'_gt1']=int((v>1).sum())
            totals.append(t)
            for target in ('risk8','risk7','risk_hand_leg','risk_hand_shorts','risk_hand_main','risk_cuff_main','risk_sleeve_main',
                            'risk_body_sleeves','risk_skin_sleeve','risk_overlap','risk_hand_scarf','risk_hand_metal','risk_body_main','risk_arm_main','risk_upper_main'):
                v=vector(r,target);u=vector(orig,target)
                p=vector(r,target.replace('risk','pairs')) if target!='risk7' else None
                idx=int(v.argmax());first=next((f"{z['clip']} {z['frame']}"for z in r if float(z[target])>=40),'')
                groups.append(dict(**key,metric=target,ge12=int((v>=12).sum()),ge40=int((v>=40).sum()),
                     crossings=int((p>0).sum()) if p is not None else '',pairs=int(p.sum()) if p is not None else '',
                     max_mm=peak(v),p95_mm=np.percentile(v,95),first40=first,argmax=(r[idx]['clip']+' '+r[idx]['frame'])if v[idx]>0 else '',
                     added12_vsA=int(((u<12)&(v>=12)).sum()),added40_vsA=int(((u<40)&(v>=40)).sum()),lost40_vsA=int(((u>=40)&(v<40)).sum())))
    motion=fid(folder)
    for name,rows in [('totals',totals),('groups',groups),('fidelity',motion)]:
        write(source/(name+'.csv'),rows)
    summary={k:[{a:b for a,b in r.items()}for r in d if r['clip']=='all'] for k,d in [('all',totals),('groups',groups)]}
    summary.update(max_elbow_flex_change_deg=max(r['flex_peak_error_deg']for r in motion),fingerprint=sha(Path(__file__)))
    with (source/'summary.json').open('x',encoding='utf8')as f:json.dump(summary,f,indent=1,ensure_ascii=False)
    for r in summary['all']:print(r)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',default='data')
    ap.add_argument('--out',default='audit')
    a=ap.parse_args()
    folder=P.parent/a.input;source=P/a.out
    assert folder.resolve().parent==P.parent and source.resolve().parent==P
    aggregate(folder,source)
