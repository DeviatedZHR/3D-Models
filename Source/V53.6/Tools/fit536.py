from ctx536 import *
from scipy.interpolate import PchipInterpolator
def make():
 d=k.v*0;r=k.ramp
 orig=k.v;t=old[0,:pc].astype('d')
 X,y,z=t.T;x=abs(X)
 def at(h,m):return PchipInterpolator(h,m)(z.clip(min(h),max(h)))
 # Shared affine gradient over multiple garment layers, preserving the order of the folded pleats.
 waist=[765,795,840,885,930,980,1020,1050,1100,1150,1200,1250,1300,1340]
 sx=at(waist,[0,.008,.047,.069,.073,.064,.047,.039,.012,.012,.023,.037,.022,0])
 sy=at(waist,[0,.003,.025,.065,.08,.068,.041,.02,0,0,0,0,0,0])
 back=sy*y*r(y,-52,70)
 front=at([770,810,867,925,980,1045,1100,1150,1180,1216,1245,1270,1300,1324,1344,1360],[0,.2,4.8,9.3,10.3,7.5,2.6,2.4,4.,12.,17.5,17.4,11.8,6.6,2.,0])
 wt=r(-y,12,94)
 i=k.select('Dress 0940 0943 0937 0974 Cascade Middle Turn 0952 0953 0948 0949 0950')
 d[i,0]=(-X*sx*(1-r(z,1160,1245)*r(x,81,134)))[i]
 d[i,1]=(front*wt-back)[i]
 j=k.select('0937 0943 0974')
 d[j]*=(r(-y[j],17,83)*r(126-x[j],0,42))[:,None]
 for n in ['0948','0949','0950']:
  j=k.lab==n;d[j,1]=at([1096,1146,1190,1232,1260,1298,1320],[1,5,9,17.3,18,13,10])[j];d[j,0]=0.
 # Rigid rotation for brooch and threading ring together about their shared seat.
 j=k.select(k.buckle);base=t[j]-[0,-158,1312];a=-.108;c=np.cos(a);b=np.sin(a)
 d[j]=base@np.array([[1,0,0],[0,c,-b],[0,b,c]])-base+[0,11.3,0]
 from body536 import calf
 j=k.select(k.sock);d[j]=calf(t[j])
 p0=np.clip((x-94)/27,0,1)
 d[j,0]+=(np.sign(X)*p0*(3.6*np.exp(-((z-400)/51)**2)*r(54-abs(y-11),0,32)+3.8*r(z,435,474)))[j]
 rear=(k.lab=='Dress')&(x>68)
 d[rear,0]+=(np.sign(X)*2.1*r(x,68,92)*r(y,-18,19)*r(64-abs(z-1260),0,33))[rear]
 for n in ['0965','0966']:
  j=k.lab==n;d[j]=np.mean(d[j],axis=0)+[2.9 if n=='0965' else -4.5,0,0]
 np.save(U6/'wear.npy',d)
if __name__=='__main__':make()
