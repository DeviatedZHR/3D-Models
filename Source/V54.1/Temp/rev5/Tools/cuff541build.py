from cuff541frame import *
def assign(A,B): # A = cuff, B = sleeve
 # pair by monotone angles about wrist center
 theta=lambda p:np.arctan2(p[:,1],p[:,0])
 sgn=np.sign(np.cross(A,np.roll(A,-1,0))[:,2].sum())
 x=np.unwrap(theta(A)*sgn)
 y=np.unwrap(theta(B)*sgn)
 print('angular',np.rad2deg(np.diff(x)).round(1).min(),np.rad2deg(np.diff(y)).round(1).min())
 order=np.argsort(np.mod(y-x[0],np.pi*2))
 start=order[0]
 n=len(B);ix=(np.arange(n)+start)%n
 y=np.unwrap(theta(B[ix])*sgn)
 y+=np.round((x[0]-y[0])/(2*np.pi))*np.pi*2
 # nearest cyclic correspondence
 x=(np.arange(len(x))*2*np.pi/len(x)*.06+.94*(x-x[0]))+x[0]
 y=(np.arange(len(y))*2*np.pi/len(y)*.06+.94*(y-y[0]))+y[0]
 j=np.argmin(np.abs(np.angle(np.exp(1j*(y[None,:]-x[:,None])))),1)
 c=ix[j]
 # fractional transfer
 allids=np.arange(-n,n*2);ay=np.unwrap(theta(B[ix[allids%n]])*sgn)
 ay+=np.round((x[0]-ay[n])/(2*np.pi))*np.pi*2
 j=np.searchsorted(ay,x);u=(x-ay[j-1])/(ay[j]-ay[j-1])
 return ix[(j-1)%n],ix[j%n],u,c
def topology(kw):
 k,s,w,star=kw;I,J,P,M,o=align(*kw)
 A=P[k][171,I];B=P[s][171,J]
 l,h,m,c=assign(A,B)
 N=len(I);Q=len(J)
 faces=[]
 for t in range(3):
  for i in range(N):
   j=(i+1)%N
   faces.extend([[t*N+i,t*N+j,(t+1)*N+j],[t*N+i,(t+1)*N+j,(t+1)*N+i]])
 last=4*N
 for i in range(N):
  j=(i+1)%N
  a,b=3*N+i,3*N+j
  d=(c[j]-c[i])%Q
  if d>=Q/2:raise Exception((i,d,c))
  r=0
  while r<d and r<d//2:
   faces.append([a,last+(c[i]+r+1)%Q,last+(c[i]+r)%Q]);r+=1
  faces.append([a,b,last+(c[i]+r)%Q])
  while r<d:
   faces.append([b,last+(c[i]+r+1)%Q,last+(c[i]+r)%Q]);r+=1
 F=np.array(faces,'i')
 return I,J,P,M,o,l,h,m,F
def calc(A,B,l,h,m,z=16):
 Ax=unit((B.mean(1)-A.mean(1)))
 C=B[:,l,:]*(1-m[:,None])+B[:,h,:]*m[:,None]
 return np.concatenate([A,*[(1-t)*A+t*C+a*z*Ax[:,None]for t,a in [(.28,.78),(.68,1.02),(.91,.42)]],B],1)
if __name__=='__main__':
 for kw in pairs:
  k,s,w,star=kw;I,J,P,M,o,l,h,m,F=topology(kw)
  D=calc(P[k][:,I],P[s][:,J],l,h,m)
  print(k,len(F),D[171].min(0),D[171].max(0),m)
  np.savez(T/f'cuff{k}.npz',I=I,J=J,l=l,h=h,m=m,F=F,D=D,**P)
