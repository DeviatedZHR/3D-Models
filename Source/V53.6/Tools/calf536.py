from ctx536 import *
from fit535 import sample
z=[180,240,300,320,337,350,365,390,415,460,500,650,700,760]
w=np.load(U6/'film.npy',mmap_mode='r');data={}
for n,p,f in [('S1',k.original(0),k.F[k.fl=='0972']),('T1',old[0,pc:scut],k.T),('U1',w[0,pc:scut],k.T)]:
 m=np.array([[[np.ptp(g[:,0]),np.ptp(g[:,1])] for g in sample(z,p*np.array([sg,1,1]),f,True)] for sg in [1,-1]])
 data[n]={h:a for h,a in zip(z,m.mean(0).round(3).tolist())}
 print(n, data[n])
dump6('calf536.json',data)
