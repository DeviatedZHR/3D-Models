"""Quick per-packet readout. Includes the historical fixed F016/F064/F107/F117/F125 panels."""
from groups import np,P,sys
for mode in sys.argv[1:] or ['raw','V45','V46']:
    x=np.load(P/mode/'seat-projection.npz')['data'][:,1].astype(float)
    values=[np.load(P/mode/('seat'+s+'.npz'))for s in ['','-details']]
    d=dict(values[0]);d.update(dict(values[1]))
    print(mode,str(np.load(P/mode/'seat-projection.npz')['support_hash'])[:8])
    for i in [15,63,106,116,124]:
        a=x[i]
        print(f'F{i+1:03d}',round(100*a[5]/a[4],1),round(100*a[1]/a[0],1),round(100*a[3]/a[0],1),a[[4,5,9,10]].astype(int),np.array([d[k][i]for k in ['maxMesh','white_areaRatio','white_thin','white_back','white_fold150','white_e200','white_edgeMax','coat_areaRatio','coat_thin','coat_fold150','coat_e200','coat_edgeMax']]).round(2),d['hits'][i,[3,7,8],1].round(2))
    q=x.sum(0)
    print('coverage',round(100*q[5]/q[4],2),round(100*q[1]/q[0],2),'exposed',round(100*q[3]/q[0],2),'low',round((100*x[:,5]/x[:,4]).min(),1),np.argmin(x[:,5]/x[:,4])+1)
    print('peak',round(d['dmax'].max(),2),d['dmax'].argmax()+1,'folds',d['folds'].max(0),d['folds'].sum(0),'major',int((d['views'][:,:8,:,0].max((1,2))>=12).sum()),'hits',d['hits'][:,:9,1].sum(0).round(0))
    for k in ['white_edgeMax','white_e200','white_fold150','white_thin','coat_edgeMax','coat_e200','coat_fold150','coat_thin','whiteFrontRear_mm','shellWhite_mm','shellCoat_mm','shellHand_mm']:
        r=d[k]
        print(k,round(float(r.max()),2),r.argmax()+1,round(float(r.mean()),2),int((r>0).sum()))

