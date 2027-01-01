"""Pose correction of the left middle fold after the coat yields to the palm."""
import numpy as np
from body12 import _base,_set,smooth
def apply(sc,ob):
    o=ob['Middle']
    ar=next(x for x in sc.objects if x.type=='ARMATURE')
    p=_base(o)
    x,y,z=p.T
    w=smooth((x-137.)/34.)*smooth((995.-z)/60.)
    d=np.zeros_like(p)
    d[:,0]=-5.1*w
    # Ease the oblique top corner under the common hip support.
    s=smooth((x-85.)/29.)*smooth((y+91.)/31.)*np.exp(-((z-1082.)/26.)**2)*(z-1082.)*.08
    d[:,0]+=s
    d[:,2]-=s
    _set(o,ar,'中叠裙避让 L','DEF-Thigh_1.L',p,d,'min(1,max(0,(-bend-.86)/.48))')
    return dict(vertices=int(np.count_nonzero(np.linalg.norm(d,axis=1)>1e-4)),peak_mm=float(np.linalg.norm(d,axis=1).max()),control='DEF-Thigh_1.L')

