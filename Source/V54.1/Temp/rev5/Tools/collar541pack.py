from collar541solve import *
anchor=np.array([1214,1228,1232,1236,3254,3255,3256,3258,3258,3252,3245,5,18,23,387,387,393,397,401,406,406,411,416])
delta=a['0972'][:,anchor]+a['n'][:,anchor]*margin[:,None]-a['0937'][:,rim]
W=form()
for i in [int(sys.argv[1])]:
 j=i%3;h=i//3%5;u=i//15%7;g=1
 d=W.copy();d[rim]=0;d=d*[0.,.12,.2][j];d[rim]=np.eye(len(rim))
 amp=np.array([0.,[.6,.70,.75,.85,.9][h],1,1,1,[.35,.54,.68,.78,.91][h],[.14,.22,.37,.48,.60][h],0,0,0,0, 0.,[.6,.70,.75,.85,.9][h],1,1,.945,1,[.35,.54,.68,.78,.91][h],[.14,.22,.37,.48,.60][h],0,0,0,0])
 shift=delta.copy()
 if g:shift[...,2]=np.maximum(shift[...,2],-u)
 out=a['0937']+np.einsum('jp,fpk->fjk',d*amp,shift,optimize=True)

 ix=np.load(T/'collarmapping.npy')
 use=amp>0
 np.savez(Path(__file__).with_name('collar541.npz'),rim=rim[use],anchors=anchor[use],margin=margin[use],weight=(d*amp)[ix][:,use],limit=u)
 np.savez(T/'collartrial.npz',out=out)

