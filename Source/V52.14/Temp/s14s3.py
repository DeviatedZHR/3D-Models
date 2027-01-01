"""Sleeve transfer. Units in this module are millimetres.
Contour samples taken on the user's neck-normalised administrator and U1
in A and matched upright stances (PMX main garment, arm descendants > .45).
The source sleeve mesh, joins and UV chart stay editable. The target fields
are applied before skinning. No timeline lookup at playback.
"""
from core14 import activate,rigof
import numpy as np
from sleeve13 import chart,coords,smooth,length
from sleeve12 import mesh,points,spin

# Horizontal x-extrema in the retargeted reference and U1, indexed by height.
# Upper inner side is intentionally unconstrained where the sleeve meets the trunk.
Z=[960,980,1000,1020,1040,1060,1080,1100,1120,1140,1160,1180,1200,1220,1240,1260,1280,1300,1320]
D_OUT=[342,331,321,305,299,289,279,268,259,251,243,233,226,209,200,193,183,175,173]
D_IN=[199,180,173,166,160,154,149,144,139,134,128,122,117,111,106,90,92,85,85]
R_OUT=[316,326,320,316,312,301,295,278,270,264,258,253,241,240,219,198,191,189,183]
R_IN=[223,220,214,212,212,205,195,183,167,154,145,140,140,142,141,132,124,131,139]
L_OUT=[312,325,319,315,310,298,291,281,267,261,256,251,241,235,213,195,190,189,183]
L_IN=[214,210,202,200,201,192,184,174,161,150,144,138,139,141,140,132,127,131,139]
# Room for the original blue skirt, chest cut and sleeve cuff.
LIMIT=[220,210,201,193,184,170,160,153,146,140,135,134,135,137,139,132,125,131,139]
# Perpendicular section extrema along the inclined arm axis in the A stance
L=[90,110,130,150,170,190,210,230,250,270,290,310,330,350,370,390,410]
D_HI=[42,43,40,39,44,46,44,47,46,47,48,51,53,54,50,59,59]
D_LO=[-38,-42,-47,-51,-56,-61,-64,-67,-69,-72,-74,-76,-77,-78,-78,-69,-69]
D_DP=[92,91,87,84,86,94,89,88,91,94,98,102,106,109,119,114,123]
U_HI=[49,46,46,49,53,49,51,53,56,56,63,68,66,67,65,61,59]
U_LO=[-38,-36,-43,-46,-43,-43,-49,-54,-58,-64,-69,-63,-75,-73,-71,-71,-70]
U_DP=[96,91,96,91,93,94,99,104,113,121,127,125,119,152,143,131,121]
def curve(t,x,y,dx=5.):
 return sum(np.interp(t+s*dx,x,y)*w for s,w in [(-2,.08),(-1,.24),(0,.36),(1,.24),(2,.08)])
def spare(m,p):
 if m.attributes.get('pin50_2') is None:return np.ones(len(p))
 lock=[v.index for v in m.vertices if m.attributes['pin50_2'].data[v.index].value]
 if not lock:return np.ones(len(p))
 return smooth((np.min(length(p[:,None]-p[None,lock]),axis=1)-13.)/20.)
def basis(p,sg,factor,alpha):
 l,x,y,R=chart(p,sg)
 interp=lambda a:curve(l,L,a,8.)
 pos=smooth((x-4.)/32.);neg=smooth((-x-3.)/34.)
 # Retain the flared end of the historical cuff and provide extra clearance.
 dx=(interp(D_HI)-interp(U_HI)+2.8)*pos+(interp(D_LO)-interp(U_LO)+2.)*neg
 dy=(interp(D_DP)/interp(U_DP)-1.)*y*.57
 a=factor*alpha*smooth((l-65.)/69.)*smooth((365.-l)/61.)
 return a[:,None]*(dx[:,None]*R[1]+dy[:,None]*R[2])
def vertical(v,sg,factor,alpha,neutral):
 x,y,z=v.T;x=x*sg
 lo=R_IN if sg<0 else L_IN;hi=R_OUT if sg<0 else L_OUT
 m=curve(z,Z,lo);M=curve(z,Z,hi)
 # Give the transition from the sleeve cap to the biceps a gradual pitch.
 t=curve(z,Z,D_OUT,11.)+3.8+8.*smooth((z-1235.)/45.)
 outer=t-M
 lower=np.maximum(curve(z,Z,D_IN,9.),curve(z,Z,LIMIT,8.)-(4. if sg>0 else 0.))
 if not neutral:
  # Compensate the extra distance from the torso in the original action.
  m=curve(z,Z,[226,220,212,203,209,196,189,181,172,164,157,150,147,148,146,136,127,132,139])
  M=curve(z,Z,[318,345,343,336,332,317,313,304,285,278,271,264,256,245,232,204,195,192,185])
  outer=t+np.clip(.052*(1340-z),0,21)-M
  lower=lower+np.clip(.035*(1340-z),0,15)
 inner=lower-m
 # Blend in a single smooth field across the fabric and metal cuff fittings.
 a=smooth((1322.-z)/70.)*smooth((z-940.)/59.)*alpha
 u=(x-m)/np.maximum(42.,M-m)
 out=smooth((u-.50)/.5)
 back=smooth((y+8.)/46.)*smooth((x-m-24.)/54.)
 # At the elbow, flatten the protruding rear fold without flattening the anterior fold.
 extra=smooth((100.-abs(z-1227.))/55.)
 dx=out*outer+smooth((.65-u)/.60)*inner
 dx+=-3.6*back*extra
 dy=-.12*(y-5.)*smooth((110.-abs(z-1175.))/71.)
 dy-=.105*(y+5.)*smooth((100.-abs(z-1090.))/57.)
 # Keep the seated inner wrist area coupled to its untouched white cuff.
 pos=np.where(neutral,271.,292.)+.31*(1020.-z)
 radius=np.sqrt((x-pos)**2+(y+19.)**2)
 a*=1.-smooth((1140.-z)/62.)*smooth((67.-radius)/25.)
 a*=1.-smooth((z-1188.)/44.)*smooth((191.-x)/30.)*smooth((39.-y)/40.)
 return (factor*a)[:,None]*np.stack([sg*dx,dy,np.zeros_like(y)],1)
def relax(m,p,q,alpha,factor,sg):
 # Filter transverse folds while preserving the grain direction.
 e=np.array([i.vertices[:] for i in m.edges],int)
 e=np.vstack([e,e[:,::-1]])
 i,j=e.T
 l,x,y,R=chart(p,sg)
 a=alpha*smooth((l-92.)/30.)*smooth((320.-l)/40.)
 w=1./np.maximum(1.,length(q[i]-q[j]))
 w=w/np.maximum(.000001,np.bincount(i,w,minlength=len(q))[i])
 u=q.copy()
 for it in range(9):
  t=np.stack([np.bincount(i,w*c[j],minlength=len(q)) for c in u.T],1)
  u+=(t-u)*.60*a[:,None]
 d=u-q
 d[:,2]=0.;d[:,1]*=.78
 return factor*d*np.minimum(.91,10./np.maximum(length(d),.00001))[:,None]
def write(key,p):
 key.foreach_set('co',np.ascontiguousarray(p*.001,'f').ravel())
def apply(sc,ob,k):
 arm=rigof(sc);factor=.55 if k=='A1' else 1.
 report={}
 for sg,side,parts in [(1,'L',['0938','0941','0955']),(-1,'R',['0939','0942','0956'])]:
  for n in parts:
   o=ob[n];m=o.data;activate(sc,0);p=coords(m.vertices);alpha=spare(m,p)
   body=n in ('0938','0939')
   b=basis(p,sg,factor,alpha) if body else np.zeros_like(p)
   shifts={}
   for f in [1,171]:
    activate(sc,f)
    v=points(mesh(o))
    d=vertical(v,sg,factor,alpha,f==171)
    if body:d+=relax(m,p,v+d,alpha,factor,sg)
    spin0=spin(arm,o)
    inv=np.linalg.inv(spin0.transpose((0,2,1))@spin0+np.eye(3)*.0002)@spin0.transpose((0,2,1))
    shifts[f]=np.einsum('ijk,ik->ij',inv,d)
   activate(sc,0)
   for key in m.shape_keys.key_blocks:
    d=b.copy()
    if key.name=='V523_RelaxFit':d=shifts[1]
    if '袖内缘松量' in key.name:d=b+shifts[171]-shifts[1]
    write(key.data,coords(key.data)+d)
   write(m.vertices,p+b)
   if body:
    key=o.shape_key_add(name='V5214 · 袖山活动松量 '+side,from_mix=False)
    write(key.data,p)
    dr=key.driver_add('value').driver;dr.type='SCRIPTED'
    for label,bone,axis in [('s','UpperArm_1','Y'),('e','Forearm_1','Y'),('a','Wrist','Y'),('b','Wrist','Z'),('u','UpperArm_1','Z'),('v','Forearm_1','Z')]:
     var=dr.variables.new();var.type='TRANSFORMS';var.name=label;t=var.targets[0];t.id=arm;t.bone_target='DEF-'+bone+'.'+side;t.transform_type='LOC_'+axis;t.transform_space='WORLD_SPACE'
    dr.expression='max(min(1,max(0,(s-e-.012)/.046)),min(1,max(0,(v-u+.150)/.11)),min(1,max(0,(b-v+.130)/.080)))'
   m.shape_keys.update_tag();m.update()
   report[n]=[round(float(length(d).max()),3)for d in (b,shifts[1],shifts[171])]
 activate(sc,0)
 return report

