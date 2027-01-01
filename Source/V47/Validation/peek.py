"""Read a compact clip result written by layers.py."""
from scan import *
def ratio(x,a,b):return np.divide(100*x[...,a],x[...,b],out=np.full(x.shape[:-1],np.nan),where=x[...,b]>0)
def peek(root,key):
    files=[root/k/(key+'.npz')for k in ['Fast','Layers']]
    source=max((p for p in files if p.exists()),key=lambda p:p.stat().st_mtime)
    q=np.load(source)
    x=q['projections'];a=x.sum(0)
    print(source)
    print('angles',q['angles'].tolist())
    print('shown shorts',ratio(a,3,0).round(2))
    print('main-covers',ratio(a,2,0).round(2))
    print('main-covers V46 fixed target',ratio(a,18,16).round(2))
    print('front +35 white covers upper and all, V46 fixed target upper',ratio(a[1],5,4).round(3),ratio(a[1],1,0).round(3),ratio(a[1],20,19).round(3))
    print('shown shorts whole',ratio(a.sum(0),3,0).round(3),'worst rear',np.nanmax(ratio(x[:,7],3,0)).round(2),'F',q['frames'][np.nanargmax(ratio(x[:,7],3,0))])
    for k,i in enumerate(q['frames']):
        if i not in [5,16,64,87,106,107,117,125]:continue
        print('F%03d'%i,ratio(x[k],3,0).round(2),'upper',x[k,1,5],'/',x[k,1,4],'peak',q['peakDelta'][k].round(2),'white/coat thin',q['white_thin'][k],q['coat_thin'][k])
    if 'geometry'in q:
        geo=q['geometry'];vis=q['visibility'][:,:,:,0].max(2)
        for j,g in enumerate(q['groups']):
            print(g,'pairsFrames',int((geo[:,j,0]>0).sum()),'visible12',int((vis[:,j]>=12).sum()),'visible40',int((vis[:,j]>=40).sum()),'max',vis[:,j].max().round(2))
if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else P/'Results'
    for key in sys.argv[2:] or ['seat']:peek(root,key)

