"""Create a UTF-8 frame ledger, orthographic pixel ledger and per-clip JSON from measured arrays."""
from groups import *
from projection import labels,angles
import csv,hashlib
MODES=['raw','V45','V46']
KEYS=[16,64,107,117,125]
def simple(x):
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float):
        assert np.isfinite(x)
        return round(x,6)
    if isinstance(x,Path):return str(x)
    return x

def packet(c,m,check_hash=True):
    key=c['id'];o=P/m
    z,d,p,h=[dict(np.load(o/(key+q+'.npz')))for q in ('','-details','-projection','-self')]
    meta=json.loads(str(z.pop('meta')))
    spec=json.loads(str(d.pop('spec')))
    body_hash=digest(Q/'Body'/'support.npz')
    if check_hash:
        assert spec['shell']['sha']==str(h.pop('sha'))==str(p['support_hash'])==body_hash
        expected=[path(c)/(key+'.bin'),site/'character.glb.gz']
        if m!='raw':expected+=[layer(c,m)/(key+'-'+k+'.gz')for k in ['pose','collision']]
        assert meta['inputSHA']=={x.name:digest(x)for x in expected},(key,m,'re-measure modified response')
    assert p['labels'].tolist()==labels
    assert np.array_equal(p['angles'],angles)
    assert not h.pop('rest').any()
    assert np.array_equal(z['dmax'],d['maxMesh'])
    assert np.allclose(d['RH849_mm']+d['RH850_mm']+d['LH849_mm']+d['LH850_mm'],z['hits'][:,3,1])
    assert np.allclose(d['frontBack_mm']+d['frontWhite_mm']+d['backWhite_mm'],z['hits'][:,8,1])
    assert meta['frames']==c['frames'] and meta['fps']==c['fps']
    assert len(z['hits'])==len(d['changed'])==len(h['self946_mm'])==len(p['data'])==c['frames']
    assert (p['data'][:,1,4]>0).all()
    d.update(h)
    return meta,spec,z,d,p['data']

def span(mask):
    idx=np.diff(np.r_[0,mask,0])
    lo=np.where(idx>0)[0]
    hi=np.where(idx<0)[0]
    if not len(lo):return []
    i=np.argmax(hi-lo)
    return [int(lo[i])+1,int(hi[i])]
def tally(c,m,packed):
    meta,spec,z,d,x=packed
    v=z['views'][:,:,:,0].max(2)
    hits=z['hits']
    counts=hits[:,:,0]
    group={}
    for j,name in enumerate(meta['groups']):
        jv=v[:,j]
        group[name]=dict(geometry=int((counts[:,j]>0).sum()),visible=int((jv>0).sum()),major=int((jv>=12).sum()),severe=int((jv>=40).sum()),intersectionSum=hits[:,j,1].sum(),peakView=jv.max(),peakSpan=hits[:,j,2].max(),peakDepth=hits[:,j,3].max())
    lens=v[:,:8].max(1)
    u=x[:,1]
    a=u.sum(0)
    b=x.sum((0,1))
    ratio=u[:,5]/u[:,4]
    n=c['frames']
    summary=dict(id=c['id'],label=c['label'],mode=m,frames=n,fps=c['fps'],inputs=meta['inputSHA'],rig=meta['rigSHA'],geometry=int((counts[:,:8].max(1)>0).sum()),visible=int((lens>0).sum()),major=int((lens>=12).sum()),severe=int((lens>=40).sum()),majorLongest=span(lens>=12),majorSeconds=(lens>=12).sum()/c['fps'],depth=hits[:,:8,3].max(),span=hits[:,:8,2].max(),handChange=z['dhand'].max(),groups=group,
        topUpperPct=100*a[5]/a[4],topUpperMinPct=100*ratio.min(),topUpperMinFrame=int(ratio.argmin())+1,topAllPct=100*a[1]/a[0],topMainPct=100*a[2]/a[0],topShownPct=100*a[3]/a[0],topUpperShownPct=100*a[7]/a[4],topShownNoShellPct=100*a[14]/a[0],allViewsShownPct=100*b[3]/b[0],allViewsLargestShownPct=100*(x[:,:,3]/x[:,:,0]).max(),shownFrames=int((x[:,:,3]>0).any(1).sum()),noWhiteProjection=int((x[:,:,11]==0).sum()),noVisibleWhite=int((x[:,:,12]==0).sum()),noShellBackgroundPixels=b[9],shellNearestPixels=b[10],shellClipped=x[:,:,13].max(),
        sumFold=z['folds'].sum(0).astype(int).tolist(),maxFold=z['folds'].max(0).astype(int).tolist(),velPeak=z['vel'].max(),accPeak=z['acc'].max(),dvelPeak=z['dvel'].max(),daccPeak=z['dacc'].max(),firstMax=d['maxMesh'][0],lastMax=d['maxMesh'][-1])
    summary['series']={k:dict(min=v.min(),max=v.max(),peakF=int(v.argmax())+1,sum=v.sum(),mean=v.mean(),nonzero=int((v!=0).sum()))for k,v in d.items()}
    return summary

def export(c,m,packed,frames,views):
    meta,spec,z,d,x=packed
    for f in range(c['frames']):
        row=dict(id=c['id'],mode=m,F=f+1,time_s=f/c['fps'])
        one=dict(row)
        for j,(yaw,pitch)in enumerate(angles):
            view=dict(one,yaw=yaw,pitch=pitch,**dict(zip(labels,x[f,j])))
            views.append(view)
        row.update({k:v[f] for k,v in d.items()})
        for k in ['vel','acc','dvel','dacc','dhand']:row[k]=z[k][f]
        for k in ['floor','slip','near']:
            for j in range(2):row[k+str(j)]=z[k][f,j]
        for k,v in zip(['thin','flat','back','fold90','fold150'],z['folds'][f]):row[k]=v
        row['mainVisibleMM']=z['views'][f,:8,:,0].max()
        for j,name in enumerate(meta['groups']):
            for k,v in zip(['pairs','mm','span','depth','objects'],z['hits'][f,j]):row[name+'_'+k]=v
            row[name+'_proj']=z['views'][f,j,:,0].max()
        for k,v in zip(labels,x[f,1]):row['top_'+k]=v
        frames.append(row)

def save(file,rows):
    with (P/file).open('w',encoding='utf-8-sig',newline='')as f:
        out=csv.DictWriter(f,fieldnames=rows[0].keys())
        out.writeheader()
        for r in rows:out.writerow({k:simple(v)for k,v in r.items()})
def generate(keys):
    frame=[];view=[];record={};spec=None
    for c in items('raw',keys):
        k=c['id'];data={}
        for m in MODES:
            if m=='V45'and k not in old:continue
            info=packet(c,m)
            if spec is None:spec=info[1]
            assert info[1]==spec
            if m!='raw':assert data['raw']['rig']==info[0]['rigSHA']
            data[m]=tally(c,m,info);export(c,m,info,frame,view)
        record[k]=data
        print(k,[(m,int(y['major']),round(float(y['topUpperPct']),2))for m,y in data.items()])
    save('frames.csv',frame);save('views.csv',view)
    save('keyframes.csv',[r for r in frame if r['id']=='seat' and r['F'] in KEYS])
    result={'spec':spec,'clips':record,'support':digest(site/'support.gz'),'ledger':{k:digest(P/k)for k in ['frames.csv','views.csv','keyframes.csv']}}
    (P/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=1,default=simple,allow_nan=False),'utf8')
    print('Rows',len(frame),'views',len(view))
if __name__=='__main__':generate(sys.argv[1:])

