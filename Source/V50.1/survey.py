from geometry import *
from readout import *
p=xyz[sel(943)][346]
x,y,z,a,b=np.mgrid[-10:12:4,-12:16:4,-12:13:6,0:1.01:.10,0:1.01:.2].reshape(5,-1)
k=a+b<=1.00001;dp=np.c_[x,y,z][k];wt=np.c_[1-a-b,b,a][k]
v=p+dp*.001;gaps=[]
for k,f in [('guide',38),('guide',7),('legacy',749),('overhead',26),('young',10),('soft',50)]:
 r,B=at(k,f);bd=anatomy(k,f,r,B)[972];x=lbs(v,np.broadcast_to([3,63,64],wt.shape),wt,r,B)
 for h in [0,1]:gaps.append(gap(bd[0]+h*bd[1],x)[:,0])
t=np.stack(gaps,1);scores=np.minimum(t-1.,0)
e=(scores**2).sum(1)+.025*length(dp)**2+.002*(np.maximum(0,t-20)**2).sum(1)
for i in e.argsort()[:5]:print('BEST',dp[i],wt[i].round(2),t[i].round(1))
for wq in [[0,0,1],[.1,0,.9],[.1,.2,.7],[.4,.2,.4],[.6,.2,.2]]:
 score=e+1e6*length(wt-wq);i=np.argmin(score);print('BEST',dp[i],wt[i].round(2),t[i].round(1))
