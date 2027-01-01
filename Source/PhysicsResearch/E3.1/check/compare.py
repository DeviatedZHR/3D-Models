"""Aggregate E3.1 independently checked clips. Requires all specified run.py results."""
import argparse,json,csv,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
def read(f):
    with f.open(encoding='utf-8-sig',newline='')as fd:return list(csv.DictReader(fd))
def write(f,rows):
    with f.open('x',encoding='utf-8-sig',newline='')as fd:
        w=csv.DictWriter(fd,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def nums(rows,k):return [float(r[k])for r in rows]
def ranges(values,threshold=2):
    out=[]
    for i,v in enumerate(values,1):
        if v<=threshold:continue
        if out and i==out[-1][-1]+1:out[-1][-1]=i
        else:out.append([i,i])
    return ' '.join(str(a)if a==b else str(a)+'-'+str(b)for a,b in out)
def longest(values,threshold):
    n=z=0
    for v in values:
        z=z+1 if v>threshold else 0;n=max(n,z)
    return n
def maxima(values):return max(values),values.index(max(values))+1
def sides(seq):
    for side in 'LR':yield side,[r for r in seq if r['side']==side]
def overall(rows,k):
    vals=nums(rows,k)
    return [max(vals[i],vals[i+1])for i in range(0,len(vals),2)]
def group(k,stage,n,h,risk,gaps,orig):
    key=dict(clip=k,stage=stage,frames=n)
    for label,x in [('hand',overall(h,'depth_mm')),('forearm',overall(h,'forearm_depth_mm')),('band',overall(h,'wrist_band_depth_mm')),('union',[max(y)for y in zip(*(overall(h,k)for k in ['depth_mm','forearm_depth_mm','wrist_band_depth_mm']))])]:
        peak,at=maxima(x)
        key.update({label+'_'+u:v for u,v in dict(peak=peak,frame=at if peak else '',gt0=sum(z>0 for z in x),gt2=sum(z>2 for z in x),longest_gt0=longest(x,0),longest_gt2=longest(x,2),gt2_s=longest(x,2)/24,intervals_gt2=ranges(x)).items()})
    for field in ['pairs_strict','forearm_pairs_strict','distal_pairs','forearm_trunk_pairs','lower_self_pairs']:
        key[field+'_frames']=sum(y>0 for y in overall(h,field))
        if field!='lower_self_pairs':key[field+'_sum']=int(sum(nums(h,field)))
    seq=[float(y['tangentStep_mm'])for y in h if int(y['pairMask'])]
    key['mask_pairs']=len(seq);key['slip_sum']=sum(seq);key['slip_mean']=sum(seq)/len(seq)
    for name in ('938_943','939_943','943_940','943_937'):
        d=nums(gaps,'max_'+name);key[name+'_peak']=max(d);key[name+'_gt1']=sum(x>1 for x in d)
    grp=[]
    for name in risk[0]:
        if not name.startswith('risk'):continue
        x=nums(risk,name);a=nums(orig,name);p=nums(risk,'pairs_'+name[5:])if name.startswith('risk_')else None
        peak,f=maxima(x)
        row=dict(clip=k,stage=stage,metric=name,max_mm=peak,argmax=f if peak else '',intersect=sum(z>0 for z in p)if p else '',pairs=int(sum(p))if p else '')
        for t in (12,40):
            added=[i+1 for i,(v,w)in enumerate(zip(a,x)) if v<t<=w]
            lost=[i+1 for i,(v,w)in enumerate(zip(a,x)) if v>=t>w]
            row['ge'+str(t)]=sum(v>=t for v in x)
            row['added'+str(t)]=len(added);row['lost'+str(t)]=len(lost)
            row['added'+str(t)+'_frames']=' '.join(map(str,added))
        diff=[v-w for v,w in zip(x,a)]
        row['max_increase_mm']=max(0,max(diff));row['max_increase_frame']=diff.index(max(diff))+1 if max(diff)>0 else ''
        grp.append(row)
    return key,grp
def run(target,stages):
    totals=[];risks=[];trajectory=[];sliding=[];inputs={}
    for clip,n in [('seat',125),('rise',181)]:
        windows=[(1,n)]+([(15,23),(60,68),(113,121)]if clip=='seat'else[(9,17)])
        for st in stages:
            src=P/(clip+'_'+st)
            def rows(name):
                f=src/(name+'.csv')
                inputs[str(f.relative_to(P).as_posix())]=hashlib.sha256(f.read_bytes()).hexdigest()
                return read(f)
            hands=rows('hands');risk=rows('risk');gaps=rows('seams')
            assert len(hands)==n*2 and len(risk)==len(gaps)==n
            assert all((r['clip'],r['stage'],int(r['frame']),r['side'])==(clip,st,i//2+1,'LR'[i%2])for i,r in enumerate(hands))
            if st=='A':base=risk;mask=nums(hands,'pairMask')
            else:assert nums(hands,'pairMask')==mask
            t,g=group(clip,st,n,hands,risk,gaps,base);totals.append(t);risks.extend(g);trajectory.extend(rows('trajectory'))
            for side,s in sides(hands):
                for lo,hi in windows:
                    sub=s[lo-1:hi]
                    gap=nums(sub,'clearance_mm');prox=nums(sub,'unsigned_wrist_weight_min_mm')
                    vals=nums(sub[:-1],'tangentStep_mm');mv=[float(r['tangentStep_mm'])for r in sub[:-1]if int(r['pairMask'])]
                    sliding.append(dict(clip=clip,stage=st,side=side,lo=lo,hi=hi,frames=hi-lo+1,all_steps=len(vals),sum_mm=sum(vals),peak_mm=max(vals),fixed_steps=len(mv),fixed_sum_mm=sum(mv),fixed_peak_mm=max(mv)if mv else '',min_signed_mm=min(gap),max_signed_mm=max(gap),near_prox_2_and_no_hand_pen=sum(v>=0 and p<=2 for v,p in zip(gap,prox)),peak_prox_mm=max(prox)))
    target.mkdir()
    for name,rows0 in [('totals',totals),('groups',risks),('trajectory',trajectory),('sliding',sliding)]:write(target/(name+'.csv'),rows0)
    inputs['compare.py']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (target/'sources.json').write_text(json.dumps(inputs,indent=1),encoding='utf8')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',default='summary')
    ap.add_argument('--stages',nargs='+',default=['A','C','C1'],choices=['A','C','C1'])
    a=ap.parse_args()
    target=P/a.out
    if target.resolve().parent!=P or a.stages[0]!='A':raise RuntimeError('Use a fresh local folder and first stage A')
    run(target,a.stages)

