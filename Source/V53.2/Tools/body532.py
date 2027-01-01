"""V53.2 shoulder slope and upper arm envelope. Millimetres, rig-space calibration."""
import numpy as np
def sm(t):
    s=np.clip(t,0.,1.)
    return s*s*(3.-2.*s)
def profile(u,nodes):
    # Piecewise cubic Hermite curves with free end tangents.
    x,y=np.array(nodes).T
    d=np.gradient(y,x)
    i=np.clip(np.searchsorted(x,u)-1,0,len(x)-2)
    w=x[i+1]-x[i]
    t=np.clip((u-x[i])/w,0.,1.)
    return y[i]+(y[i+1]-y[i])*sm(t)+w*t*(1.-t)*(d[i]*(1.-t)-d[i+1]*t)
def slopes(p):
    x,y,z=p.T;u=np.abs(x)
    top=profile(u,[(38,1409),(46,1405.5),(58,1400.7),(77,1397.8),(94,1393.4),(106,1388.4),(114,1383.7),(123,1376.4),(132,1368.2),(140,1360.)])
    old=profile(u,[(38,1409),(46,1403),(58,1394.3),(75,1393.8),(95,1391.1),(108,1389.4),(114,1388.6),(132,1370.),(140,1360.)])
    amount=(top-old)*sm((u-41.)/14)*sm((147.-u)/14)
    amount*=1.-.8*sm((-y-4)/8)*sm((66-u)/12)
    amount*=sm((z-1330.)/53.)*sm((1430.-z)/17)*sm((47.-np.abs(y))/30.)
    delta=np.zeros_like(p);delta[:,2]=amount
    return delta
def arms(p):
    x,y,z=p.T;u=np.abs(x);d=np.zeros_like(p)
    outer=profile(z,[(1110,0),(1150,1),(1190,4.6),(1210,5.2),(1230,7.6),(1250,10.0),(1270,9.0),(1290,6.4),(1320,3.8),(1350,1.3),(1370,0)])
    inner=profile(z,[(1110,0),(1150,.8),(1190,3.8),(1210,6.7),(1230,11.2),(1250,11.2),(1270,6.55),(1290,1.1),(1310,0),(1350,0),(1370,0)])
    center=170.+.335*(1220-z)
    t=sm((u-center+20.)/40.)
    amount=((1.-t)*inner+t*outer)*sm((u-112.)/21)*sm((z-1110)/33)*sm((1370-z)/22)
    d[:,0]=-np.sign(x)*amount
    return d
def apply(sc,ob,aa=1.,ss=1.,ra=.23,rs=.66):
    from sleeve12 import frame,spin,mesh,points
    frame(sc,171)
    o=ob['0972'];m=o.data;keys=m.shape_keys
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    p=points(mesh(o));shoulder=slopes(p)*ss;upper=arms(p)*aa
    delta=shoulder+upper
    keep=np.linalg.norm(delta,axis=1)>1.e-5
    inv=np.linalg.inv(spin(arm,o)[keep])
    whole=np.einsum('ijk,ik->ij',inv,delta[keep])
    base=np.einsum('ijk,ik->ij',inv,(shoulder*rs+upper*ra)[keep])
    for k in [None,*keys.key_blocks]:
        b=k.data if k else m.vertices;name=k.name if k else ''
        pos=np.empty_like(p,dtype='f');b.foreach_get('co',pos.ravel())
        d=base
        if name=='V523_RelaxFit':d=whole
        if name.startswith('529'):d=np.where((p[keep,0]>0)[:,None],whole,base)
        if name.startswith('V5215'):
            sig=1 if name.endswith('L')else -1
            d=np.where((sig*p[keep,0]>0)[:,None],0.,base)
        pos[keep]+=d*.001;b.foreach_set('co',pos.ravel())
    keys.update_tag();m.update();o.update_tag()
    frame(sc,171);res=points(mesh(o));frame(sc,0)
    return dict(moved=int(keep.sum()),max_arm_shift_mm=float(abs(upper[:,0]).max()),shoulder_dz_mm=[float(shoulder[:,2].min()),float(shoulder[:,2].max())],fit_error_mm=float(np.abs(res-p-delta).max()))

def anatomical_profile(p,tri,h,e,sgn):
    xz=p[:,[0,2]].copy();xz[:,0]*=sgn
    # Exact triangle cuts. Retaining one winding suffices for closed cross-sections.
    a=xz[tri].reshape(-1,2);b=xz[np.roll(tri,1,axis=1)].reshape(-1,2)
    def section(axis,q):
        mask=(a[:,axis]<=q)&(q<b[:,axis])
        u,v=a[mask],b[mask]
        return (u+(v-u)*((q-u[:,axis])/(v[:,axis]-u[:,axis]))[:,None])[:,1-axis]
    xs=np.arange(40,151,5);top=np.array([section(0,x).max()for x in xs])
    arm=[]
    for z in range(1280,1159,-5):
        t=section(1,z);t=t[t>111]
        ux,vx=t.min(),t.max();axis=(h[0]+(e[0]-h[0])*(h[2]-z)/(h[2]-e[2]))*sgn
        arm.append([z,ux,vx,(ux+vx)/2,axis,(ux+vx)/2-axis])
    arm=np.array(arm)
    return dict(shoulder=np.round(np.c_[xs,top],3).tolist(),arm=arm.round(3).tolist(),
                peak_second_delta_mm=round(float(abs(np.diff(top,2)).max()),3),
                largest_turn_deg=round(float(abs(np.rad2deg(np.diff(np.arctan(np.diff(top)/5.)))).max()),3),
                mean_arm_axis_deviation_mm=round(float(abs(arm[:,5]).mean()),3))
def audit():
    from pathlib import Path
    import json,sys
    root=Path(__file__).resolve().parents[1]
    study='--isolated'in sys.argv
    rec=dict(stance='F171 relaxed',shoulder_columns=['absolute X mm','skin upper Z mm'],
             arm_columns=['Z mm','inner |X| mm','outer |X| mm','front envelope midpoint mm','upper-arm bone axis mm','signed lateral offset mm'],
             notes='Shoulder trace via horizontal coordinate sampling. Arm centre is the midpoint of the silhouette at each stature, not the centre of mass. Positive offset points away from body. Peak second difference uses 5 mm steps, X=40..150.',
             models={})
    for k in (['Q1','body532']if study else ['R0','R1']):
        pth= (root.parent/'V53.1' if study else root)/'Temp'
        key='Q1' if study else k
        d=dict(np.load(pth/(key+'.npz')))
        rel=dict(np.load(pth/('natural'+key+'.npz')))
        flag=d['ids'][d['part']]=='0972';p=rel['v'][0,flag].astype('d')
        tri=d['f'][flag[d['f'][:,0]]]-np.flatnonzero(flag)[0]
        if k=='body532':
            iso=dict(np.load(root/'Temp/bodyposed.npz'));p=iso['p'];tri=iso['f']
        def joint(n):return rel['joints'][0,rel['names'].tolist().index(n)]
        rec['models'][k]={side:anatomical_profile(p,tri,joint('shoulder'+side),joint('elbow'+side),sign) for side,sign in [('R',-1),('L',1)]}
        for side,m in rec['models'][k].items():
            print(k,side,'peak bend (mm)',m['peak_second_delta_mm'],'angle (deg)',m['largest_turn_deg'],'mean |midline-bone| (mm)',m['mean_arm_axis_deviation_mm'])
    path=root/'Audit'/('bodyIsolated.json' if study else 'body532.json')
    path.write_text(json.dumps(rec,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':audit()
