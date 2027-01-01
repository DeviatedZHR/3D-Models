from model import *
import sys,csv
from itertools import groupby
from math import floor
CH=['手与主衣片','手与领巾','手与金属','手与腿及贴身层','袖口与主衣片','袖身与主衣片','袖与领巾','腿及贴身层与主衣片','主衣片之间','袖与金属','头发与肩衣及立领']
SPLITS={'dev':'开发集','holdout':'独立验证集'}
MODES={'raw':'原始','auto':'自动'}
names=['major','extra','all']+NAMES
parts=[slice(0,8),slice(8,11),slice(0,11)]+[slice(i,i+1)for i in range(len(NAMES))]
def longest_streak(mask):
    return max([0]+[sum(1 for _ in g) for x,g in groupby(mask) if x])
def stat(x):
    return {k:float(v) for k,v in zip(['max','mean','p95','p99'],[x.max(),x.mean(),*np.percentile(x,[95,99])])}if x.size else {}
def pack(z):
    rows=[]
    for mode in MODES:
        d=z[mode]
        c=d['info']
        data=dict(id=c['id'],split=c['split'],label=c['label'],mode=mode)
        for f in range(c['frames']):
            a=d['views'][f,:,:,0]
            i,j=np.unravel_index(np.argmax(a[:8]),a[:8].shape)
            score=a[i,j];sev=int(score>0)+int(score>=12)+int(score>=40)
            loc=d['views'][f,i,j,1:]/score if score else np.zeros(3)
            rec=dict(**data,index=f,F=f+1,time_s=round(f/c['fps'],5),primary_geometry=int(d['hits'][f,:8,0].sum()>0),
                primary_visible_class=sev,primary_mm=round(float(score),6),group=NAMES[i] if score else '',yaw=j*45,pitch=(-1)**int(j)*8,
                world_x=round(loc[0],3),world_y=round(loc[1],3),world_z=round(loc[2],3))
            for e,name in enumerate(NAMES):
                h=d['hits'][f,e,:]
                rec[name+'_pairs']=int(h[0])
                rec[name+'_visible_mm']=round(float(a[e].max()),6)
                rec[name+'_span_mm']=round(float(h[2]),6)
                if e in [0,1,2,7]:rec[name+'_solid_mm']=round(float(h[3]),6)
            for name,value in zip(['area10','area1','opposite','bend90','bend150'],d['folds'][f]):rec[name]=value
            for k in ('vel','acc','dvel','dacc','dmax','dhand'):rec[k]=round(d[k][f],6)
            for k in ['slip','near','floor']:
                for side,val in zip('LR',d[k][f]):rec[k+side]=round(float(val),6)
            rec.update({k:round(float(v[f]),6)for k,v in d['extra'].items()})
            rows.append(rec)
    return rows

def read_case(c):
    z={}
    for mode in MODES:
        root=P/mode/c['split']
        d=dict(np.load(root/(c['id']+'.npz')))
        d['info']=json.loads(str(d.pop('meta')))
        assert all(d['info'][k]==c[k]for k in ['id','split','frames','fps'])
        for filename,sha in d['info']['inputSHA'].items():
            path=(M if filename.endswith('.bin')else A if filename=='character.glb.gz'else A/'lab')/filename
            assert digest(path)==sha,filename+' changed'
        extra=dict(np.load(root/(c['id']+'-extra.npz')))
        d['s_meta']=json.loads(str(extra.pop('spec')))
        d['extra']=extra
        assert len(d['hits'])==c['frames']==len(extra['frontRearPairs'])
        z[mode]=d
    assert z['raw']['info']['rigSHA']==z['auto']['info']['rigSHA']
    return z

def analyze(cases):
    out={}
    for mode in MODES:
        ds=[c[mode]for c in cases]
        join=lambda k:np.concatenate([d[k]for d in ds])
        extra=lambda k:np.concatenate([d['extra'][k]for d in ds])
        fps=ds[0]['info']['fps']; assert all(d['info']['fps']==fps for d in ds)
        n=sum(d['info']['frames']for d in ds)
        metrics={}
        for key,slice_ in zip(names,parts):
            u=join('hits')[:,slice_]
            h=u[:,:,0].sum(1)
            line=join('views')[:,slice_,:,0].max((1,2))
            major=line>=12
            worst=int(line.argmax())
            for d in ds:
                t=d['info']
                if worst<t['frames']:break
                worst-=t['frames']
            a=d['views'][worst,slice_,:,0]
            g,y=np.unravel_index(np.argmax(a),a.shape)
            metrics[key]=dict(geom=int((h>0).sum()),pairs=int(h.sum()),visible=int((line>0).sum()),
               light=int(((line>0)&(line<12)).sum()),medium=int(((line>=12)&(line<40)).sum()),severe=int((line>=40).sum()),
               major=int(major.sum()),seconds=float(major.sum()/fps),
               longest=max(longest_streak(d['views'][:,slice_,:,0].max((1,2))>=12)for d in ds),
               peak=float(line.max()),mean=float(line.mean()),p95=float(np.quantile(line,.95)),
               worst=dict(id=t['id'],frame=worst,group=NAMES[g+slice_.start],yaw=int(y)*45,pitch=int((-1)**int(y)*8)),
               solid=float(u[:,:,3].max()),span=float(u[:,:,2].max()))
        quality={}
        for k in ['vel','acc','dvel','dacc','dmax','dhand']:quality[k]=stat(join(k))
        for i,k in enumerate(['area10','area1','opposite','bend90','bend150']):
            v=join('folds')[:,i]
            quality[k]=dict(peak=int(v.max()),count=int(v.sum()),frames=int((v>0).sum()))
        quality['slip']=stat(join('slip')[join('near')])
        quality['sole_min_mm']=float(join('floor').min())
        quality['scrape']=int((join('floor').min(1)<-10).sum())
        quality['supplement']={k:stat(extra(k)) for k in ds[0]['extra']}
        quality['supplement']['frontRearFrames']=int((extra('frontRearPairs')>0).sum())
        quality['supplement']['armpitMinP1']=float(extra('armpitP1').min())
        out[mode]=dict(n=n,fps=fps,metrics=metrics,quality=quality)
    for key in names:
        raw=out['raw']['metrics'][key];auto=out['auto']['metrics'][key]
        auto['change']=float(1-auto['major']/raw['major'])if raw['major'] else None
    return out
def create(dev):
    z=[c for c in json.loads((M/'clips.json').read_bytes()) if not dev or c['split']=='dev']
    cases=[read_case(c)for c in z]
    out={}
    for split in (['dev'] if dev else list(SPLITS)):
        out[split]=analyze([v for v,c in zip(cases,z)if c['split']==split])
        for mode in MODES:
            a=out[split][mode];m=a['metrics']['major'];q=a['quality']
            print(split,mode,a['n'],m['major'],m['severe'],round(m['mean'],2),round(m['solid'],2),list(a['metrics'][k]['major']for k in NAMES),'q',[(k,round(q[k]['max'],2))for k in ['dmax','dvel','dacc']],[q[k]['peak']for k in ['area10','area1','opposite','bend90','bend150']])
    out['clips']={c['id']:dict(**analyze([v]),**c)for v,c in zip(cases,z)}
    dest=P/'Scratch'if dev else P
    dest.mkdir(exist_ok=True)
    out['spec']=cases[0]['raw']['s_meta']
    out['metadata']=[{mode:v[mode]['info'] for mode in MODES}for v in cases]
    (dest/'summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    with (dest/'frames.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=None
        for v in cases:
            r=pack(v)
            if w is None:w=csv.DictWriter(f,fieldnames=r[0]);w.writeheader()
            w.writerows(r)
    return out,cases
if __name__=='__main__':create('--dev'in sys.argv)

