"""Join all independently computed V47 measurements and validate their identifiers."""
from motion import *
from rig import zones
from layers import grp
from sight import angles,view_labels
from itertools import groupby
def value(a):
    if isinstance(a,np.generic):a=a.item()
    if isinstance(a,float):
        assert np.isfinite(a)
        return round(a,6)
    return a
def count(x):return int(x.sum())
def pct(x,a,b):return round(float(100.*x[a]/x[b]),6) if x[b] else None
def streak(x):return max([0]+[sum(1 for _ in v)for k,v in groupby(x)if k])
def ranges(x):
    a=np.diff(np.r_[0,x,0])
    return [[int(i+1),int(j)]for i,j in zip(np.flatnonzero(a==1),np.flatnonzero(a==-1))]
def item(c,source,validate=True):
    key=c['id'];n=c['frames']
    def read(name):return dict(np.load(source/name/(key+'.npz')))
    a,b,o,v=map(read,['Auto','LBS','Old','Layers'])
    allsrc={label:json.loads(str(q['source']))for label,q in zip(['Auto','LBS','Old','Layers'],[a,b,o,v])}
    assert n==len(a['totals'])==len(b['totals'])==len(o['totals'])==len(v['geometry'])==len(v['projections'])
    assert list(a['zones'])==list(b['zones'])==list(o['zones'])==zones
    assert np.array_equal(a['rest'],b['rest']) and list(v['groups'])==grp and np.array_equal(v['frames'],np.arange(n)+1)
    assert list(v['viewlabels'])==view_labels and np.array_equal(v['angles'],angles)
    if validate:
        clip,anim=read_anim(key)
        for label in ['Auto','LBS','Old']:
            src=allsrc[label]
            assert src['motion']==sha(clip),label
            if label=='Old':
                assert src['shell']==sha(Q/'Body/support.npz')
            else:
                for k in ['body','shorts','rings']:assert src[k]==sha(Q/'Anatomy'/(k+'.npz')),(label,k)
                if label=='Auto':
                    assert src['delta']==sha(Q/'Anatomy/Delta'/(key+'.npz'))
        old=allsrc['Layers']
        assert old[key+'.bin']==sha(clip)
        assert old['character.glb.gz']==sha(site/'character.glb.gz')
        for k in ['body','shorts']:assert old[k+'.npz']==allsrc['Auto'][k]
        assert old[key+'.npz']==allsrc['Auto']['delta']
        if key=='legacy':
            for k,h in old.items():
                if not k.endswith(('npz','bin')):assert h==sha(site/k)
            assert 'legacy-overlay.gz'in old
        else:
            layer=site/'lab' if c['folder']==Q/'Motion' else c['folder']/'lab'
            for name in ('pose','collision'):
                k=key+'-'+name+'.gz'
                assert old[k]==sha(layer/k),k
    oldpath=Q/'QA/V46'
    prev={}
    if (oldpath/(key+'.npz')).exists():
        rec=dict(np.load(oldpath/(key+'.npz')))
        assert json.loads(str(rec['meta']))['inputSHA'][key+'.bin']==allsrc['Auto']['motion']
        prev=dict(geo=rec['hits'],vis=rec['views'],px=np.load(oldpath/(key+'-projection.npz'))['data'])
        assert np.array_equal(prev['px'][:,:,0],v['projections'][:,:,16]) and np.array_equal(prev['px'][:,:,4],v['projections'][:,:,19]),key
    return a,b,o,v,prev,allsrc
def grade(geo,vis):
    anyhit=geo[:,:,0].sum(1)>0
    length=vis[:,:,:,0].max((1,2))
    return {'geo':count(anyhit),'minorOrWorse':count(length>0),'major':count(length>=12),'severe':count(length>=40),
            'longestMajor':streak(length>=12),'segments':ranges(length>=12),'peakVis':round(float(length.max()),4)}
def inspect(c,source,validate=True):
    a,b,o,v,prev,src=item(c,source,validate)
    n=c['frames'];key=c['id']
    meta={'clip':{k:r for k,r in c.items()if k!='folder'},'source':src}
    out={'F':np.arange(1,n+1)}
    for name,q in [('Auto',a),('LBS',b),('Old',o)]:
        d=meta[name]={}
        l=q['totals'];allbody=l[:,:9]
        anyhit=allbody[:,:,0].sum(1)>0
        lo=allbody[:,:,1].sum(1)
        out[name+'_body_pairs']=allbody[:,:,0].sum(1).astype('i')
        out[name+'_body_mm']=lo
        d['self']=count(anyhit);d['maxSelf_mm']=value(lo.max())
        arm_lumbar=np.isin(np.arange(9),[0,1,2,3,4])
        d['jointUnion']=count(allbody[:,arm_lumbar,0].sum(1)>0)
        d['allButHand']=count(np.delete(allbody,[5,6],axis=1)[:,:,0].sum(1)>0)
        for j,g in enumerate(zones):
            out[name+'_'+g+'_pairs']=l[:,j,0].astype('i')
            out[name+'_'+g+'_mm']=l[:,j,1]
            out[name+'_'+g+'_span']=l[:,j,2]
            d[g]=dict(frames=count(l[:,j,0]>0),peak_mm=value(l[:,j,1].max()),sum_mm=value(l[:,j,1].sum()),peak_F=1+int(l[:,j,1].argmax()))
        if name=='Old':continue
        for attr,x in q.items():
            if x.shape!=(n,):continue
            out[name+'_'+attr]=x
            d[attr]=dict(min=value(x.min()),max=value(x.max()),mean=value(x.mean()),minF=1+int(x.argmin()),maxF=1+int(x.argmax()))
        d['maxAdjacentLitres']=value(abs(np.diff(q['body_litres'])).max())
        d['coincidentRest']=int(q['rest'][:,:,0].sum())
    geo=v['geometry'];vis=v['visibility'];px=v['projections']
    info=meta['dressed']={'primary':grade(geo[:,:8],vis[:,:8]),'extended':grade(geo,vis)}
    if prev:meta['prior']={'primary':grade(prev['geo'][:,:8],prev['vis'][:,:8])}
    for j,k in enumerate(grp):
        out[k+'_pairs']=geo[:,j,0].astype('i')
        out[k+'_line']=geo[:,j,1]
        out[k+'_span']=geo[:,j,2]
        out[k+'_vis']=vis[:,j,:,0].max(1)
        info[k]=grade(geo[:,j:j+1],vis[:,j:j+1])
        if prev and j<11:
            meta['prior'][k]=grade(prev['geo'][:,j:j+1],prev['vis'][:,j:j+1])
    info['maxHandInside']=value(geo[:,16,3].max())
    out['handInside']=geo[:,16,3]
    out['maxPrimary']=vis[:,:8,:,0].max((1,2))
    out['primaryGeo']=geo[:,:8,0].sum(1)
    info['coatWarning']=count(v['coat_thin']>0)
    info['whiteWarning']=count(v['white_thin']>0)
    info['clipped']=count(px[:,:,13])
    info['whiteInvisible']=count(px[:,:,12]==0)
    info['tightsThrough']=count(px[:,:,9])
    info['dressedThrough']=count(px[:,:,10])
    for k,x in v.items():
        if x.shape==(n,) and k!='frames':
            out[k]=x
            info[k]=dict(min=value(x.min()),max=value(x.max()),mean=value(x.mean()))
    def coverage(x,old=False):
        agg=x.sum(0)
        p=agg.sum(0)
        n=agg[1]
        s=dict(shown=pct(p,3,0),frontUpper=pct(n,5,4),frontAll=pct(n,1,0),angles=[pct(row,3,0)for row in agg],
               visible_px=int(p[3]),target_px=int(p[0]),covered_upper=int(n[5]),target_upper=int(n[4]),covered_all=int(n[1]),target_all=int(n[0]))
        if not old:s.update(fixedUpper=pct(n,20,19),fixedAll=pct(n,17,16),fixedMain=pct(p,18,16),fixedAnglesMain=[pct(row,18,16)for row in agg])
        else:s.update(fixedMain=pct(p,2,0),fixedAnglesMain=[pct(row,2,0)for row in agg])
        return s
    info['coverage']=coverage(px)
    if prev:meta['prior']['coverage']=coverage(prev['px'],True)
    buf=[];views=[]
    for i in range(n):
        row={'id':key,**{k:value(x[i])for k,x in out.items()}}
        for j,view in enumerate(px[i]):
            y=dict(id=key,F=i+1,yaw=angles[j][0],pitch=angles[j][1],
                **{k:int(x)for k,x in zip(view_labels,view)},shown=pct(view,3,0),whiteUpper=pct(view,5,4),
                whiteAll=pct(view,1,0),fixedWhite=pct(view,17,16),fixedMain=pct(view,18,16),
                shownV46=pct(prev['px'][i,j],3,0)if prev else None,mainV46=pct(prev['px'][i,j],2,0)if prev else None)
            views.append(y)
            row['shown'+str(j)]=y['shown']
            if j==1:
                row['frontUpper']=y['whiteUpper'];row['frontAll']=y['whiteAll'];row['fixedUpper']=pct(view,20,19)
        row['shown']=pct(px[i].sum(0),3,0)
        row['shownUnderPatch']=count(px[i,:,9]);row['shownDressedPatch']=count(px[i,:,10])
        buf.append(row)
    return meta,buf,views
def csvsave(dest,rows):
    with dest.open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
keys=[5,16,64,87,106,107,117,125]
def create(source,out,only=None,validate=True):
    out.mkdir(exist_ok=True,parents=True)
    rows=[];views=[];data={}
    for key,c in clips().items():
        if only and key not in only:continue
        meta,v,w=inspect(c,source,validate)
        data[key]=meta
        rows.extend(v);views.extend(w)
        print(key,len(v),meta['Auto']['self'],meta['Auto']['jointUnion'],meta['dressed']['primary']['major'],
              meta['dressed']['coverage']['shown'],'clipped',meta['dressed']['clipped'],flush=True)
    if validate and not only:
        assert len(rows)==2372 and len(views)==18976 and len(data)==18
    csvsave(out/'frames.csv',rows)
    csvsave(out/'views.csv',views)
    csvsave(out/'keyframes.csv',[r for r in rows if r['id']=='seat'and r['F'] in keys])
    ledger={n:sha(out/n) for n in ['frames.csv','views.csv','keyframes.csv']}
    (out/'summary.json').write_text(json.dumps({'clips':data,'ledger':ledger},ensure_ascii=False,indent=1),'utf8')
    return rows,views,data
if __name__=='__main__':create(P/'Results',P)

