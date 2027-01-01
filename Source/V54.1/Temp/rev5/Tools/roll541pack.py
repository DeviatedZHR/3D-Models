from roll541solve import *
r=c['rim'];WW=np.load(T/'rollweights.npy')[int(sys.argv[1])]if len(sys.argv)>1 else np.load(T/'rollw.npy')
ww=WW[m]
q=c['weight'][np.unique(m,return_index=True)[1]]
q[[126,129,218,219,842,371]]=0
C=ww@q[rim]
C[:,9]=0
C[:,8]=ww[:,13]
np.savez(R/'Tools/roll541.npz',rim=r,anchors=c['anchors'],margin=c['margin'],limit=c['limit'],weight=C,lift=np.load(T/'rolllift.npy')[int(sys.argv[1]),m],trim=(ww[:,1]*8.5+ww[:,10]*6.0))
