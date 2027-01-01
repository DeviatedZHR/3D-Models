"""Aggregate the independent readbacks. Each observation in summary.csv = worst side per frame."""
from pathlib import Path
import csv,json
import numpy as np
P=Path(__file__).resolve().parent
def read(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def stats(rows,key,limit=0.,op='>',time='frame'):
    peaks={}
    for r in rows:
        if not r[key]:continue
        v=float(r[key])
        k=(r['clip'],r[time])
        if k not in peaks or peaks[k][0]<v:peaks[k]=(v,r.get('side',r.get('source','')))
    vals=[v[0] for v in peaks.values()]
    assert np.isfinite(vals).all()
    ix=int(np.argmax(vals));keys=list(peaks)
    def desc(k):return ' '.join(k)+' '+peaks[k][1] if k else ''
    bad=[k for k,(v,s) in peaks.items() if (v>limit if op=='>' else v>=limit)]
    run=longest=0;prev=triple=None
    for k in bad:
        run=run+1 if prev and prev[0]==k[0] and float(k[1])==float(prev[1])+1 else 1
        if run==3 and not triple:triple=k
        prev=k;longest=max(run,longest)
    return dict(n=len(keys),maximum=max(vals),peak=desc(keys[ix]),p95=np.percentile(vals,95),threshold=op+str(limit),count=len(bad),first=desc(bad[0]) if bad else '',third_consecutive=desc(triple),longest=longest)
def main():
    rows=[];tim=[]
    for name in ['E0','E1','E2','E2-R']:
        st='E2' if name=='E2-R' else name
        dest=P/'relief' if name=='E2-R' else P/'results'
        base=dest if name=='E2-R' else P
        local,seams,half,risk=([r for r in read(f) if r['stage']==st] for f in [dest/'local.csv',dest/'seams.csv',dest/'half.csv',base/'risk_frames.csv'])
        for c in ['all',*dict.fromkeys(r['clip'] for r in local)]:
            def sub(z):return [r for r in z if c=='all' or r['clip']==c]
            def add(metric,group,key,*a,**kw):
                rows.append(dict(stage=name,clip=c,metric=metric,**stats(group,key,*a,**kw)))
            x,y,h,v=map(sub,(local,seams,half,risk))
            for k,t in [('938','943'),('939','943'),('943','940'),('943','937')]:
                add(k+'-'+t,[r for r in y if r['source']==k and r['target']==t],'max_mm',1)
            for l in [.5,1,2]:add('body>'+str(l),x,'body_d_mm',l)
            for key in ['pin_d_mm','free_d_mm','nonadjacent_pairs','self_total_mm','stretch_max','stretch_p95','area_lt01','fold90','fold150','delta1_peak','delta2_peak']:
                add(key,x,key,1 if key.startswith('stretch') else 0)
            add('half',h,'vertex_depth_mm',2)
            for group in ['8','7','_sleeve_main','_skin_sleeve','_body_sleeves']:
                for l in [12,40]:add('risk'+group+'_'+str(l),v,'risk'+group,l,'>=','timeline')
            add('cloth_intersection',v,'length_sleeve_main',0,'>','timeline')
            add('cloth_pairs',v,'pairs_sleeve_main',0,'>','timeline')
        if name!='E0':
            vals=np.array([float(r['e1_ms' if name=='E1' else 'e2_ms_incl_e1']) for r in read(dest/'timings.csv')])
            tim.append(dict(stage=name,sum_ms=vals.sum(),first_ms=vals[0],median_without_first=np.median(vals[1:]),p95_without_first=np.percentile(vals[1:],95)))
    write(P/'summary.csv',rows);write(P/'timing_summary.csv',tim)
    print(len(rows),'metric rows')
if __name__=='__main__':main()
