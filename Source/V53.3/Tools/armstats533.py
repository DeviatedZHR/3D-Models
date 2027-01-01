"""F000 forearm, upper arm and wrist sections. Requires NumPy and the local evaluation data."""
import numpy as np, json
from pathlib import Path
R=Path(__file__).resolve().parents[1];TMP=R/'Temp'
regions={
    'upper':('upper',80,200),
    'forearm':('forearm',0,210),
    'near_elbow':('forearm',0,100),
    'toward_wrist':('forearm',105,210),
    'wrist':('forearm',215,240)
}
def unit(x):return x/np.linalg.norm(x)
def axes(a,b,sign):
    along=unit(b-a);width=unit(np.cross(along,[0.,1.,0.]))*sign;depth=np.cross(width,along)*sign
    return np.stack([width,depth,along],axis=1)
def sample(pts,t):
    mask=(pts[:,0,2]<t)!=(pts[:,1,2]<t)
    a,b=pts[mask].transpose(1,0,2)
    q=a+(b-a)*((t-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    xy=q[np.linalg.norm(q[:,:2],axis=1)<55,:2]
    if len(xy)<8:return None
    x,y=(xy-xy.mean(0)).T
    arc=np.sort(np.arctan2(y,x))
    if np.diff(np.r_[arc,arc[0]+2*np.pi]).max()>1.15:return None
    return [round(float(v),5) for v in np.ptp(xy,0)]
def model(k):
    ref=k in ('D','X')
    a=dict(np.load(TMP/(('refs' if ref else '')+k+'.npz')))
    skin=(a['part']==9 if ref else a['ids'][a['part']]=='0972')
    f=a['f'][skin[a['f']].all(1)]
    edges=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[0,2]],f[:,[1,2]]]),1),axis=0)
    names=a['names'].tolist();i=a['frames'].tolist().index(0);v=a['v'][i].astype('d')
    out={}
    for side,sign in [('L',1),('R',-1)]:
        sh,el,wr=(a['joints'][i,names.index(n+side)].astype('d') for n in ('shoulder','elbow','wrist'))
        out[side]={}
        for part,start,end,low,high in [('upper',sh,el,80,200),('forearm',el,wr,0,240)]:
            q=(v-start)@axes(start,end,sign)
            pts=q[edges]
            pts=pts[np.linalg.norm(pts[:,:,:2],axis=2).min(1)<75]
            out[side][part]={t:sample(pts,t) for t in range(low,high+1,5)}
        # The administrator model omits the covered upper arm and elbow.
        # X has open mesh at the glove transition. Do not infer those sections.
        if ref:
            for part in out[side]:
                for t in out[side][part]:
                    if (k=='D' and (part=='upper' or t<105)) or (k=='X' and part=='forearm' and t>210):
                        out[side][part][t]=None
    return out
def compare(src,ref,region):
    part,lo,hi=regions[region];rows=[]
    for side in ('L','R'):
        for t in range(lo,hi+1,5):
            a=src[side][part][t];b=ref[side][part][t]
            if a is not None and b is not None:rows.append([*a,*b])
    expected=2*((hi-lo)//5+1)
    if len(rows)!=expected:return None
    u=np.array(rows);err=np.abs(u[:,:2]-u[:,2:])
    return dict(n=len(rows),width_mae=round(float(err[:,0].mean()),4),depth_mae=round(float(err[:,1].mean()),4),
                mean_width=round(float(u[:,0].mean()),4),ref_mean_width=round(float(u[:,2].mean()),4))
def main():
    allp={k:model(k) for k in ['S0','S1','X','D']}
    out=dict(frame=0,units='mm',step_mm=5,columns=['width','depth'],ranges=regions,models=allp,
              method='Cut skin triangle edges perpendicular to the F000 shoulder-elbow or elbow-wrist axis at the indicated distance from the proximal joint. Transverse width is measured along the cross product of that axis and world Y. Depth is the orthogonal direction in the same plane. Discard intersections beyond 55 mm radius. Exclude incomplete reference spans, cuts with fewer than eight crossings or an angular gap >1.15 rad. Report equal-weight mean absolute differences across both sides, valid only for full spans. Null denotes unavailable, not zero.')
    errors={k:{ref:{region:compare(allp[k],allp[ref],region)for region in regions} for ref in ('X','D')} for k in ('S0','S1')}
    out['mae']=errors
    for k in errors:
        for ref in ('X','D'):
            for part,values in errors[k][ref].items():
                if values is not None:print(k,ref,part,values)
            print(k,ref,'L45',allp[k]['L']['forearm'][45],allp[ref]['L']['forearm'][45])
    (R/'Audit/armstats533.json').write_text(json.dumps(out,indent=2,allow_nan=False),'utf8')
if __name__=='__main__':main()
