"""V53 | C3 neck tailoring. Rest-space corrections in mm, same for every shape key."""
import numpy as np

def smooth(x):
    t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def read(seq,field='co'):
    p=np.empty((len(seq),3),'f');seq.foreach_get(field,p.ravel())
    return p.astype('d')*(1000 if field=='co' else 1)
def carve(m,d,crease):
    # Never split a duplicated border. Geometry, morph targets and UV edges move together.
    p=read(m.vertices);moved=np.linalg.norm(d,axis=1)>1e-6
    for i in np.flatnonzero(moved):
        coincident=((p-p[i])**2).sum(1)<.0001
        if np.count_nonzero(coincident)>1:
            if not moved[coincident].all():d[coincident]=0.
            else:d[coincident]=d[coincident].mean(0)
    amt=np.linalg.norm(d,axis=1);sel=amt>1e-6
    for data in [m.vertices,*(b.data for b in m.shape_keys.key_blocks)]:
        a=read(data);a[sel]+=d[sel]
        data.foreach_set('co',np.ascontiguousarray(a*.001,'f').ravel())
    m.shape_keys.update_tag();m.update()
    # Only turn corners above the selected angle into hard edges. Preserve gentle rolls.
    hard=0
    if crease:
        table={}
        for poly in m.polygons:
            for i in poly.loop_indices:
                e=m.loops[i].edge_index
                if e in table and np.dot(poly.normal,table[e])<np.cos(np.deg2rad(crease)):
                    m.edges[e].use_edge_sharp=True;hard+=1
                else:table[e]=tuple(poly.normal)
        m.update()
    return dict(changed=int(sel.sum()),peak_mm=round(float(amt.max()),4),
          rms_mm=round(float(np.mean(amt**2)**.5),4),creases=hard)
def collar(p):
    # Existing top crest, gutter, rolled outer lip and underside junctions.
    d=np.zeros_like(p)
    def row(ids,a,b):d[ids,1]=a;d[ids,2]=b
    row([180,178,167,165,166,171,173],-.27,.64)
    row([182,179,175,170,104,102,100],-.76,.55)
    row([187,183,177,174],.46,-.28)
    row([192,188,184,176],-.32,.06)
    row([917,915,111],-.57,-.04)
    row([918,916,914],-.74,-.12)
    row([256,254,384,382,381,377],-.23,.56)
    row([260,261,383,380,378,374],-.63,.32)
    row([265,266,268,300],.48,-.27)
    row([267,295,296,303],-.36,.09)
    row([283,287,294,297],-.82,-.22)
    row([284,288,293,298],-.55,-.18)
    row([56,57,83,82,86,81,84],-.03,.37)
    row([88,85,87,90,91],.03,-.22)
    row([356,354,353,352,357],-.04,.34)
    row([370,366,367,368,437],.02,-.23)
    d[np.abs(p[:,0])<65]=0.
    return d
def scarf(key,p):
    # Move both faces together. Soft centre roll at the knot tapering down the blade.
    x,y,z=p.T;d=np.zeros_like(p)
    if key=='0948':
        cz=[1178,1190,1205,1215,1225,1235,1245,1255,1267,1282,1296,1306]
        cx=[59,55,48,43,38,31,23,16,9,5,2,2]
        w=[2,6,12,18,22,29,29,24,18,12,10,5];amp=2.2
    elif key=='0949':
        cz=[1158,1175,1195,1210,1225,1235,1245,1255,1267,1280,1295,1306]
        cx=[-79,-71,-61,-56,-53,-49,-46,-43,-40,-32,-24,-18]
        w=[3,7,16,24,30,33,33,30,24,20,16,10];amp=2.3
    else:
        cz=[1104,1125,1145,1155,1165,1175,1185,1195,1205,1215,1225,1235,1245,1265]
        cx=[103,98,89,84,80,73,61,54,48,37,26,22,18,6]
        w=[3,5,10,14,20,21,23,26,27,27,27,26,25,24];amp=.95
    centre=np.interp(z,cz,cx);width=np.interp(z,cz,w)
    r=(x-centre)/width
    fade=smooth((z-cz[0])/26.)*smooth((cz[-1]-z)/20.)
    fade*=smooth((width-2.)/10.)
    roll=np.exp(-(r/.49)**2)
    d[:,1]=-fade*amp*(.23+.82*roll+.12*np.sin(r*3.1))
    return d
def hook(p,amount):
    d=np.zeros_like(p);x,y,z=p.T
    # Recess the small ferrule on the coat-facing side of the loop.
    d[:]=smooth((x+123.)/4.)[:,None]*np.array([-.95,-1.7,.4])
    # Polish two small section transitions near the hanging tip, clear of the clasp.
    q=p[:364];w=smooth((-q[:,0]-136.)/6.)*smooth((1314.-q[:,2])/10.)
    d[:364,1]+=-.38*amount*w*np.exp(-((q[:,0]+144.)/2.1)**2)
    return d
def apply(sc,ob,amount=1.):
    assert 0. <= amount <= 1.
    res={}
    for k,crease in [('0937',66),('0948',58),('0949',58),('0950',58),('0958',64)]:
        if amount==0 and k!='0958':continue
        o=ob[k];m=o.data;p=read(m.vertices)
        d=hook(p,amount) if k=='0958' else amount*(collar(p) if k=='0937' else scarf(k,p))
        if k=='0958':
            # The two-point suspension reconstructs positions from local coordinates.
            # Transfer the edit to that basis instead of displacing the finished motion.
            att=[m.attributes['S529_'+c]for c in 'xyz']
            loc=np.array([[j.value for j in t.data]for t in att]).T*1000
            u,_,vt=np.linalg.svd((loc-loc.mean(0)).T@(p-p.mean(0)))
            delta=d@(u@vt).T
            for j,a in enumerate(att):
                a.data.foreach_set('value',np.ascontiguousarray((loc[:,j]+delta[:,j])*.001,'f'))
        res[k]=carve(m,d,crease)
        o.update_tag()
    return res

