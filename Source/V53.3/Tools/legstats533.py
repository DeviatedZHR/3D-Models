"""Shape descriptor for shared-leg planes, measured on the neutral evaluated meshes.
Run python -B Tools/legstats533.py after geometry533. Inputs/outputs are mm.
"""
from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R/'Audit'
def load(name):
    with np.load(T/(name+'.npz')) as f:return dict(f)
def sample(d,idx,zs,admin=False):
    v=d['v'][0];f=d['f'];m=(d['part']==idx)&(v[:,0]>0)
    e=np.unique(np.sort(np.concatenate([f[:,[i,j]] for i,j in [(0,1),(1,2),(2,0)]]),1),axis=0)
    a,b=v[e[m[e].all(1)]].transpose(1,0,2)
    sections={};radii=[]
    for z in zs:
        use=(a[:,2]>=z)^(b[:,2]>=z)
        x,y=a[use],b[use]
        u=x+(y-x)*((z-x[:,2])/(y[:,2]-x[:,2]))[:,None]
        if admin:u=u[(u[:,1]<120)&(u[:,1]>-85)&(u[:,0]<152)]
        assert len(u)>=10,(idx,z)
        u=u[:,:2];q=(u.max(0)+u.min(0))/2;span=np.ptp(u,0)/2
        norm=(u-q)/span
        th=np.rad2deg(np.arctan2(norm[:,0],-norm[:,1]))
        order=np.sort(th);gap=np.diff(np.r_[order,order[0]+360]).max()
        assert gap<45,(idx,z,gap)
        val=np.interp(np.arange(-150,210,30),th,(np.linalg.norm(norm,axis=1)-1)*span.mean(),period=360)
        sections[z]=dict(width=round(float(2*span[0]),4),depth=round(float(2*span[1]),4),max_gap_deg=round(float(gap),2),radii=val.round(4).tolist())
        radii.append(val)
    return np.asarray(radii),sections
def main():
    data={k:load(k if k in ['S0','S1'] else 'refs'+k) for k in ('S0','S1','X','D')}
    out=dict(frame=0,side='left (+X)',angles_deg=list(range(-150,210,30)),method='F000. For each horizontal section, center at its axial bounds and divide front-view and depth coordinates by their own half-extents. Polar angle zero points anteriorly, positive turns lateral. Interpolate the normalized radius, subtract 1 and multiply by mean half-extent in mm. Compare these residuals with the same measurements on X. Mean absolute descriptor difference only, not a whole-leg registration error.',skin_z=[400,700,5],sock_z=[170,460,10],models={})
    out['coverage']='X uses the exposed continuous skin of the left leg only. Upper thigh cutouts and lower accessories excluded. D covered skin cannot be used here. Stocking comparison uses the D clothing surface at 0<X<152 and -85<Y<120 excluding coat and accessories. Width only indicates fitted outer profile.'
    x,sec=sample(data['X'],9,range(400,701,5))
    out['models']['X']=dict(skin=sec,medial_knee_z560=round(float(x[32,3]),4))
    _,sD=sample(data['D'],10,range(170,461,10),True)
    out['models']['D']=dict(sock=sD)
    for k in ('S0','S1'):
        d=data[k];labels=d['ids'].tolist()
        rr,s=sample(d,labels.index('0972'),range(400,701,5))
        _,s2=sample(d,labels.index('0959'),range(170,461,10))
        mae={f'{lo}-{hi}':round(float(np.abs(rr-x)[(lo-400)//5:(hi-400)//5+1].mean()),4) for lo,hi in [(400,700),(400,490),(500,600),(610,700)]}
        out['models'][k]=dict(skin=s,sock=s2,mae_X_mm=mae,medial_knee_z560=round(float(rr[32,3]),4),sock_width_abs_D_mm=round(float(np.mean([abs(s2[z]['width']-sD[z]['width'])for z in s2])),4))
        print(k,mae,'knee -60 degrees',out['models'][k]['medial_knee_z560'],'sock vs D',out['models'][k]['sock_width_abs_D_mm'])
    print('X knee -60 degrees',out['models']['X']['medial_knee_z560'])
    (A/'legstats533.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False),'utf8')
if __name__=='__main__':main()
