"""Pack per-frame area, skin, clothing and 8-view inspection results for offline review."""
from ledger import *
from base64 import b64encode
tags=['arm0','arm1','leg0','leg1']
def pack(*selected):
    source=P/'Results'
    payload={}
    rest={}
    with (P/'palms.csv').open('r',encoding='utf-8-sig')as f:hand=list(csv.DictReader(f))
    for key,c in clips().items():
        if selected and key not in selected:continue
        a,b,o,v,prev,src=item(c,source)
        rings=dict(np.load(source/'Rings'/(key+'.npz')))
        for k,code in json.loads(str(rings['source'])).items():assert code==src['Auto'][k]
        points={}
        for tag in tags:
            f=rings[tag]
            assert f.shape[0]==c['frames']
            base=rings[tag+'_rest'][0].tolist()
            assert rest.setdefault(tag,base)==base
            points[tag]=[b64encode(f.tobytes()).decode(),np.round(rings[tag+'_areas']*100,1).tolist()]
        def ratio(px):
            return np.round(100*px[:,:,3]/np.maximum(1,px[:,:,0]),2).tolist()
        def sums(q):return np.round(q['totals'][:,:,1],2).tolist()
        def basic(q):return np.round(q,3).tolist()
        px=v['projections']
        palm=[[round(float(h[t+u+'_mm']),3)for t in ('LBS','Auto')for u in ('L','R')] for h in hand if h['id']==key]
        assert len(palm)==c['frames']
        payload[key]=dict(palm=palm,title=c['label'],n=c['frames'],fps=c['fps'],
            old=ratio(prev['px']) if prev else None,visible=ratio(px),
            pct=basic(100*px[:,1,5]/np.maximum(1,px[:,1,4])),
            target=basic(100*px[:,1,20]/np.maximum(1,px[:,1,19])),
            points=points,lbs=sums(b),auto=sums(a),shell=sums(o),span=basic(a['totals'][:,:,2]),
            vol=basic(a['body_litres']),dv=basic(a['body_peakDelta']),hand=basic(a['hand_peakDelta']),
            line=basic(v['visibility'][:,:,:,0].max(axis=2)),geo=basic(v['geometry'][:,:,1]))
    target=P/'关节与分层检查.html'
    tag='__V47_DATA__'
    template=(P/'dashboard.in').read_text('utf-8')
    info=dict(rest=rest,data=payload,rig=zones,cloth=grp,angles=angles,keys=keys)
    text=json.dumps(info,ensure_ascii=False,separators=(',',':'))
    assert '</script>' not in text and template.count(tag)==1
    target.write_text(template.replace(tag,text),'utf-8')
    print(target,target.stat().st_size,len(payload))
if __name__=='__main__':pack(*sys.argv[1:])
