from kit535 import *
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import PchipInterpolator
def sample(z,P,F,half=False):
 # Cross sections from edges rather than vertex bins, before posing.
 E=edges(F);a,b=P[E].transpose(1,0,2);ix=a[:,2]>b[:,2];a[ix],b[ix]=b[ix],a[ix]
 for i,h in enumerate(z):
  j=(a[:,2]<=h)&(b[:,2]>h)
  e=a[j];t=b[j]-e;u=e[:,:2]+t[:,:2]*((h-e[:,2])/t[:,2])[:,None]
  if half:u=u[u[:,0]>0]
  else:
   cap=np.interp(h,[751,850,920,985,1040,1100,1150,1200,1250,1280,1310,1340,1390,1450],[181,182,174,155,144,119,100,108,118,116,114,122,131,80])
   u=u[np.abs(u[:,0])<=cap]
   u=np.vstack([u,u*[-1,1]])
  yield u
def radii(u,c,w):
 h=ConvexHull(u-c);n=h.equations
 return (-n[:,2]/np.maximum(.000001,w@n[:,:2].T)).min(1)
def charts(p,leg=False):
 z=np.arange(108,530,4) if leg else np.arange(774,1387,4)
 n=128;w=np.c_[np.sin(np.arange(n)*2*np.pi/n),-np.cos(np.arange(n)*2*np.pi/n)]
 za=[774,875,950,1010,1050,1100,1160,1200,1240,1280,1320,1350,1386]
 if not leg:
  old=np.c_[z*0,np.interp(z,za,[-5,-5,-2,-4,-12,-23,-26,-22,-22,-20,-15,0,5])]
  new=old+np.c_[z*0,np.interp(z,za,[0,5,4,-7,-9,-13,-15,-23,-31,-29,-15,-4,0])]
 else:
  old=[];new=[]
 V=[];m=[]
 for u,t,zz in zip(sample(z,v,F[fl=='0972'],leg),sample(z,p,T,leg),z):
  if leg:
   old.append(.5*(u.min(0)+u.max(0)));new.append(.5*(t.min(0)+t.max(0)))
  a=radii(u,old[-1] if leg else old[len(V)],w)
  b=radii(t,new[-1] if leg else new[len(V)],w)
  V.append(b-a);m.append(b)
 old=np.array(old);new=np.array(new)
 if not leg:
  V=np.clip(V,-12,24)
  # The halter and the coat travel together. Allow the front panels to bridge the medial hollow.
  V=gaussian_filter(V,[3.65,2.75],mode=('nearest','wrap'))
  shift=gaussian_filter(new-old,[3.25,0],mode='nearest')
 else:
  V=gaussian_filter(V,[2.,2.5],mode=('nearest','wrap'));shift=gaussian_filter(new-old,[2.,0],mode='nearest')
 def field(P):
  P=P.copy();x,y,h=P.T
  sg=np.where(x<0,-1.,1.)
  c=np.column_stack([np.interp(h,z,a)for a in old.T]);vec=np.c_[abs(x),y]-c
  dirs=unit(vec);angle=np.arctan2(vec[:,0],-vec[:,1])/(2*np.pi)*n
  def lookup(A):return map_coordinates(A,[np.clip((h-z[0])/4,0,len(z)-1),angle],mode='grid-wrap',order=1)
  delta=lookup(V);mv=np.column_stack([np.interp(h,z,a)for a in shift.T])
  if not leg:
   delta*=np.interp(h,[770,870,920,980,1050,1100,1210,1350,1390],[0,.21,.56,.86,.88,.9,.98,.79,.1])
   delta+=np.interp(h,[770,870,919,970,1020,1110,1190,1240,1290,1320,1350,1380],[0,2,5,8,6,2,4,5,5,4,2,0])
   # Ease the collar near the arm joint and preserve the original lower flare.
   mv*=np.interp(h,[770,870,950,1090,1320,1360,1390],[0,.29,.55,.83,1.,.68,0])[:,None]
   delta+=ramp(-dirs[:,1],.1,.91)*np.interp(h,[1120,1190,1215,1255,1290,1310,1340,1380],[0,3,6,4,3,4,1,0])
   wt=1-ramp(abs(x),106,155)*ramp(h,1190,1325)
   d=(mv+delta[:,None]*dirs)*wt[:,None]
  else:
   target=lookup(np.array(m));gap=lens(vec)-lookup(np.array(m))+delta
   d=mv+(delta+np.clip(2.9-gap,0,4))[:,None]*dirs
   d*=ramp(h,78,174)[:,None]
  return np.c_[d[:,0]*sg,d[:,1],h*0]
 return field
def fit(p):
 t=charts(p);s=charts(p,True);D=v*0
 mask=select(shirt+' '+cuff);D[mask]=t(v[mask])
 mask=select(sock);D[mask]=s(v[mask])
 key=select('0938 0939 '+cuff)
 D[key]*=(1.-ramp(abs(v[key,0]),100,149))[:,None]*ramp(v[key,2],1240,1330)[:,None]
 edge=select('0940 0943 0937')
 D[edge]*=(1.-ramp(abs(v[edge,0]),94,127)*ramp(v[edge,1],-74,4)*ramp(v[edge,2],1170,1250))[:,None]
 # Near-rigid ornaments are moved as a set and retain their old frontal scale.
 i=select(buckle);r=v[i]-[0,-126,1317];a=.295;c=np.cos(a);b=np.sin(a)
 D[i]=r@np.array([[1,0,0],[0,c,-b],[0,b,c]])-r+[0,-24.2,0]
 for key in ['0948','0949','0950']:
  j=lab==key;u=v[j];a=u[:,2];off=D[j]
  off[:,1]=np.minimum(off[:,1],np.interp(a,[1100,1150,1200,1240,1280,1300,1320],[-10,-14,-24,-37,-38,-31,-24]))
  D[j]=off
 # Maintain a loose skirt by distributing the hip ease gradually into the back and side panels.
 x,y,z=v.T
 i=select(shirt);D[i,1]+=ramp(y[i],40,127)*np.interp(z[i],[825,900,955,1020,1070],[0,4,6,5,0])
 D[i,0]+=np.sign(x[i])*ramp(abs(x[i]),80,140)*np.interp(z[i],[810,875,930,997,1110],[0,3,4,4,0])
 # Uniform hip envelope across all front and back pleats; do not imprint the seat onto the hem.
 i=select(shirt+' '+cuff);h=ramp(z,1095,1005)
 X=abs(x)
 R0=np.interp(z,[760,802,850,890,950,995,1030,1080,1110],[0,3,14,20,20,14,11,7,3])
 Y0=np.interp(z,[760,802,850,890,942,975,1020,1060,1090,1110],[0,0,4,9,13,16,1,-6,-10,-11])
 dx=R0*np.clip(X/152,0.,1.)**1.43
 dy=np.where(y>0,ramp(y,0,77)*Y0,-np.interp(z,[760,830,890,970,1030,1080,1120],[0,3,8,11,15,13,9])*ramp(-y,0,58))
 share=np.c_[np.sign(x)*dx,dy,np.zeros_like(x)]
 D[i]+=h[i,None]*(share-D)[i]
 # Extra ease on the halter stand and the rear arc of the blue collar.
 j=lab=='Dress'
 gain=ramp(z,1374,1409)
 D[j,0]+=gain[j]*x[j]*.15
 D[j,1]+=gain[j]*np.maximum(y[j]-2,0)*.13
 b=select('0937 0943 0940 0974 0938 0939')
 gain=ramp(z,1317,1372)*ramp(y,-14,28)*ramp(X,50,105)
 D[b,2]+=gain[b]*7.5;D[b,1]+=gain[b]*4.;D[b,0]+=np.sign(x[b])*gain[b]*3
 # Smooth displacement, never the source vertices, across seams and ridges.
 from scipy.spatial import cKDTree
 ii=np.flatnonzero(select('Dress 0937 0938 0939 0940 0943 0974'))
 k=cKDTree(v[ii]);dist,idx=k.query(v[ii],32)
 a=np.exp(-0.5*(dist/12.)**2);a/=a.sum(1)[:,None]
 soft=np.einsum('ij,ijk->ik',a,D[ii[idx]])
 D[ii]+=ramp(z[ii],1050,1190)[:,None]*.19*(soft-D[ii])
 # A continuous affine cross section keeps the tiny doubled edges of the pleats intact.
 scale=ramp(z,1100,1010);K=np.interp(z,[740,810,870,930,985,1020,1075,1100],[0,.035,.108,.124,.096,.08,.06,.03])
 L=np.interp(z,[740,810,865,910,955,992,1020,1060,1100],[0,.01,.056,.133,.146,.096,.063,.046,.016])
 M=np.interp(z,[740,810,870,940,975,1010,1030,1060,1100],[0,0,0,3,1,-6,-9,-12,-13])
 affine=np.c_[K*x,M+L*y,z*0]
 D[i]+=scale[i,None]*(affine-D)[i]
 # Resist a bulge at the seam under the turned collar.
 J=select('0937 0938 0939 0940 0943 0974')
 base=ramp(z,1230,1310)*ramp(X,71,113)*ramp(y,-59,-5)
 coat=np.c_[np.sign(x)*3.4,6.+ramp(z,1320,1360)*2,ramp(z,1330,1370)*7.4]
 D[J]+=base[J,None]*(coat-D)[J]
 D[lab=='Dress',1]-=(ramp(-y,53,95)*np.exp(-((z-1297)/25)**2)*3.8)[lab=='Dress']
 D[select('0940 0937 0943'),1]-=(ramp(-y,50,95)*np.exp(-((z-1297)/33)**2)*5)[select('0940 0937 0943')]
 # No hip field is allowed on either cuff, forearm or shoulder appliques.
 mask=select('0938 0939 '+cuff);D[mask]*=ramp(z[mask],1205,1270)[:,None]
 j=select('Dress 0940 Cascade Middle Turn 0952 0953')
 gain=np.exp(-((z-1008)/48)**2)*ramp(y,-16,62)
 D[j,1]+=9.2*gain[j];D[j,0]+=gain[j]*np.sign(x[j])*3.
 # The outer hem needs room at the hip, but must clear the relaxed fingertips.
 w=ramp(X,167,233)*ramp(z,1030,951)*ramp(-y,-26,65)
 D[j,0]-=np.sign(x[j])*w[j]*np.interp(z[j],[752,826,875,923,950,1000],[0,21,25,17,9,0])
 if (U/'socks.npy').exists():
  j=select(sock+' '+shoe);D[j]=np.load(U/'socks.npy')[j]
 # Restore the original fold ordering on the two stacked pleats.
 di=np.flatnonzero(lab=='Dress')
 D[di[[3273,3229,3237]],0]+=[1.52,1.16,.33]
 D[di[656]]+=np.array([.24,-.29,0])
 return D
if __name__=='__main__':
 p=body();D=fit(p)
 for k in ['Dress','0940','0937','0943','0959','Metal']:
  print(k,np.percentile(lens(D[lab==k]),[5,50,90,100]).round(1))
 np.save(U/'offset.npy',D)
