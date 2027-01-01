from test_bind import *
sys.path.insert(0,'Browser')
from region import count
def probe():
 m,P,J,W=create()
 tx=np.arange(len(P));t=np.isin(owner,pieces[:-1]);x,y,z=np.abs(xyz[t,0]),xyz[t,1],xyz[t,2];sg=np.sign(xyz[t,0])
 U=P[t].copy()
 ids=pairs[np.isin(owner[pairs[:,0]],[938,939]),0]
 hold=ids-owner[ids]*0
 row=[]
 for k,f in [('guide',7),('guide',38),('legacy',749),('soft',50),('overhead',26)]:
  r,b=at(k,f);row.append((r,b,anatomy(k,f,r,b)[972][0]))
 for lo,hi in [(.0,.0),(1.224,1.246),(1.227,1.242),(1.229,1.239),(1.222,1.233),(1.225,1.235)]:
  q=U.copy()
  zeta=smooth((z-lo)/max(1e-8,hi-lo))
  zeta*=np.exp(-((y-.019)/.033)**2-((z-1.215)/.035)**2)
  q[:,0]-=sg*zeta*(.006*np.exp(-((x-.105)/.029)**2)-.004*np.exp(-((x-.15)/.025)**2))
  P[t]=q
  r,b,a=row[0];x1=lbs(P,J,W,r,b);scores=count('guide-007',x1,a)
  d=[gap(g,lbs(P[ids],J[ids],W[ids],r,b))[:,0].min() for r,b,g in row]
  print(lo,hi,scores,np.round(d,2))
if __name__=='__main__':probe()
