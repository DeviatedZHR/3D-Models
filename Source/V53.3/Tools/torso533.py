"""Sculpting of thorax, abdominal wall and back in rig coordinates, millimetres.
A signed offset is shared by every relative shape key and never applied to clothing.
"""
import numpy as np

def sat(x):
    s=np.clip(x,0.,1.)
    return s*s*(3.-2.*s)
def bell(x):
    return np.exp(-(x*x))
def field(p):
    x,y,z=p.T
    u=np.abs(x)
    d=np.zeros_like(p)
    # Width/height bounds keep every shoulder, axilla, sleeve-facing flank and hip crease fixed.
    height=sat((1320.-z)/37.)*sat((z-1018.)/45.)
    width=sat((93.-u)/23.)
    front=sat((-y-25.)/42.)*height*width
    back=sat((y-1.)/31.)*height*width
    # Thoracic centre, broad pectoral planes and a soft transition to the low costal arch.
    rib=1191.-.38*u-.0016*u*u
    sternal=1190.+.008*(u-12.)**2
    chest=-3.25*bell(x/18.)*bell((z-1262.)/64.)
    chest+=1.18*bell((u-43.)/27.)*bell((z-1260.)/46.)
    chest-=2.10*bell((z-sternal-16.)/17.)*bell((u-36.)/39.)
    chest+=2.02*bell((z-rib)/22.)*bell((u-46.)/38.)
    # Gentle paired planes. No transverse 'six pack' bands or exaggerated midline.
    abdomen=1.54*bell((u-25.)/25.)*bell((z-1120.)/72.)
    abdomen-=.77*bell(x/10.)*bell((z-1128.)/76.)
    flank=48.+.0045*(z-1113.)**2
    abdomen-=1.27*bell((u-flank)/13.)*bell((z-1110.)/60.)
    abdomen+=1.22*bell((u-69.)/21.)*bell((z-1098.-.32*(u-54.))/48.)
    abdomen-=1.10*bell((z-1167.)/24.)*bell(x/28.)
    # Navel interval comes from the small frontal setback on X, between Z1052 and Z1098.
    abdomen-=2.32*bell(x/7.8)*bell((z-1085.)/10.6)
    abdomen+=.61*bell((z-1068.)/21.)*bell(x/36.)
    # The dorsal midline lies inside the paired erector planes. Fan the scapula into the ribcage.
    mid=14.+3.5*bell((z-1280.)/50.)
    spine=-4.31*bell(x/mid)*bell((z-1122.)/108.)-2.61*bell(x/18.)*bell((z-1276.)/78.)
    ridge=(24.+.0013*(z-1124.)**2)
    erectors=1.23*bell((u-ridge)/17.)*bell((z-1120.)/81.)
    # Roll the previously horizontal lumbar break into the waist and diagonals.
    join=1170.-.10*u
    erectors+=2.4*bell((z-join)/15.)*bell(x/77.)
    erectors-=.85*bell((z-1129.+.22*u)/21.)*bell(x/57.)
    erectors+=.43*bell((z-1147.)/21.)*bell((u-35.)/43.)
    erectors-=.97*bell((u-50.)/16.)*bell((z-1127.)/59.)
    scapula=1.54*bell((u-48.-.26*(z-1270.))/22.)*bell((z-1273.)/37.)
    scapula-=1.28*bell((z-1225.-.43*(u-44.))/20.)*bell((u-51.)/31.)
    scapula-=.92*bell((u-70.)/16.)*bell((z-1288.)/57.)
    sacrum=-1.75*bell(x/26.)*bell((z-1050.)/44.)
    sacrum-=.92*bell((u-41.)/12.)*bell((z-1069.)/17.)
    # Keep below the original inner garment envelope at the lower abdomen.
    d[:,1]=back*(spine+erectors+scapula+sacrum)-front*(chest+abdomen)
    return d

def apply(sc,ob):
    from sleeve12 import frame,mesh,points,spin
    frame(sc,0);o=ob['0972'];m=o.data;keys=m.shape_keys
    base=points(mesh(o));delta=field(base);keep=np.linalg.norm(delta,axis=1)>1.e-5
    rig=next(a for a in sc.objects if a.type=='ARMATURE')
    dx=np.linalg.solve(spin(rig,o)[keep],delta[keep,:,None])[:,:,0]
    for key in [None,*keys.key_blocks]:
        b=m.vertices if key is None else key.data
        pos=np.empty_like(base,dtype='f');b.foreach_get('co',pos.ravel())
        pos[keep]+=dx*.001;b.foreach_set('co',pos.ravel())
    keys.update_tag();m.update();o.update_tag()
    frame(sc,0);err=float(np.abs(points(mesh(o))-base-delta).max())
    assert err<.01,err
    sections={}
    for name,w in [('chest',(base[:,2]>=1200)&(base[:,1]<0)),('abdomen',(base[:,2]<1200)&(base[:,1]<0)),('back',base[:,1]>0)]:
        sections[name]=dict(vertices=int((w&keep).sum()),max_mm=float(abs(delta[w]).max()))
    return dict(moved=int(keep.sum()),max_mm=float(abs(delta).max()),sections=sections,rest_error=err)

