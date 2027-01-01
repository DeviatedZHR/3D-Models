"""Independent decoder for the V44 historical morph and contact payloads plus V46/47 tests."""
from scan import *
import gzip
import model
def decode(path,objects,frames,first=0):
    b=gzip.decompress(path.read_bytes())
    at=4+int.from_bytes(b[:4],'little')
    lo,hi,groups=json.loads(b[4:at])
    assert hi-lo+1==frames
    tracks={}
    fields=[]
    for tag,name,rows,k in groups:
        obj=int(name.removeprefix('Game_'))
        ids=np.frombuffer(b,'<u4',k,at);at+=k*4
        assert (objects[ids]==obj).all(),(name,path)
        assert obj not in removed
        assert min(rows)>=0 and max(rows)<frames and len(set(rows))==len(rows)
        count=len(rows)*k*3
        dx=np.frombuffer(b,'<i2',count,at).reshape(len(rows),k,3);at+=count*2
        dn=np.frombuffer(b,'i1',count,at).reshape(len(rows),k,3);at+=count
        fields.append([tag,name,len(rows),k])
        for j,i in enumerate(rows):tracks.setdefault(i+first,[]).append((ids,dx[j]))
    assert at==len(b)
    return tracks,fields
removed=[559,844,848,849,850]
def get_legacy(z):
    main=json.loads((site/'full.json').read_bytes())
    turn=json.loads((site/'turn.json').read_bytes())
    full=gzip.decompress((site/'full.gz').read_bytes())
    second=gzip.decompress((site/'turn.gz').read_bytes())
    def segment(key,stride,dtype):
        at,n=main['segments'][key]
        raw=np.frombuffer(full,'u1',n,at)
        if stride:raw=np.ascontiguousarray(np.cumsum(raw.reshape(stride,-1),axis=1,dtype='u1').T)
        return raw.ravel().view(dtype)
    ids=segment('morphIds',4,'<u4')
    vec=segment('morphVec',6,'<i2').reshape(-1,3)
    initial=segment('animation',0,'<f4').reshape(576,156,7)
    w0=segment('fitWeights',0,'<f4').reshape(366,576)
    second=np.frombuffer(second,'<f4')
    n=121*156*7
    extra=second[:n].reshape(121,156,7)[24:]
    w1=second[n:].reshape(366,121)[:,24:]
    w=np.concatenate([w0,w1],axis=1)
    assert w.shape==(366,673) and np.isfinite(w).all()
    path,anim=read_anim('legacy')
    assert np.array_equal(np.concatenate((initial,extra)),anim)
    obj=z['obj']
    curves={}
    for name in set(main['faceAction'])|set(turn['faceAction']):
        curves[name]=np.array(main['faceAction'].get(name,[0]*576)+turn['faceAction'].get(name,[0]*121)[24:])
    fit_manifest=[];blocks=[]
    by_object={}
    for key,side,at,n,unit in main['morphs']:
        idx=ids[at:at+n]
        faces=np.unique(obj[idx]).tolist()
        inactive=np.isin(obj[idx],removed)
        if isinstance(key,int):
            assert key==len(fit_manifest)
            if n==0:faces=[int(main['fitNames'][key][5:9])]
            assert len(faces)==1
            assert int(main['fitNames'][key][5:9])==faces[0]
            a=w[key]
            fit_manifest.append(dict(index=key,name=main['fitNames'][key],obj=faces[0],old_surface=bool(inactive.any()),vertices=n,nonzero_frames=int(np.count_nonzero(a))))
            by_object[faces[0]]=by_object.get(faces[0],0)+1
        else:a=curves.get(key,np.zeros(673))
        # The original full-size attributes are retained only for V44. No old offset enters the new skin.
        assert len(idx)==len(np.unique(idx))
        blocks.append((idx,vec[at:at+n],unit,a))
    assert len(fit_manifest)==366
    assert sum(not q['vertices'] for q in fit_manifest)==4
    assert sum(q['old_surface'] for q in fit_manifest)==82
    first,fields=decode(site/'full-contact.gz',obj,576)
    later,tags=decode(site/'turn-contact.gz',obj,97,576)
    entries=['full.json','turn.json','full.gz','turn.gz','full-contact.gz','turn-contact.gz','character.glb.gz']
    source={name:sha(site/name)for name in entries}
    source['legacy.bin']=sha(path)
    manifest=dict(frames=len(anim),source=source,objects=by_object,weights_sha256=hashlib.sha256(w.tobytes()).hexdigest(),
        pivots_match=bool(np.array_equal(z['pivot'],pivot*1000)),fit=fit_manifest,contacts=fields+tags)
    return blocks,{**first,**later},manifest
def fit(p,parts,i):
    if parts is None:return p
    delta=np.zeros_like(p,dtype='f4')
    for ids,vec,unit,a in parts:
        if a[i]==0:continue
        delta[ids]+=vec*(unit*float(a[i]))
    return p+1000.*delta.astype('d')
def clips():
    out={}
    for sub in ['Motion','Check','Research/moves']:
        file=Q/sub/'clips.json'
        if not file.exists():continue
        for k in json.loads(file.read_bytes()):
            if k['id'] in out:continue
            out[k['id']]={**k,'folder':Q/sub}
    out['legacy']=dict(id='legacy',frames=673,fps=24,label='V44 历史',split='legacy',folder=Q/'Show')
    return out
def get_motion(z,c):
    key=c['id']
    path,anim=read_anim(key)
    n=len(anim)
    assert n==c['frames'] and c['fps']==24
    if key=='legacy':
        parts,tracks,info=get_legacy(z)
        overlay=site/'legacy-overlay.gz'
        if overlay.is_file():
            extra,fields=decode(overlay,z['obj'],n)
            for i,values in extra.items():tracks.setdefault(i,[]).extend(values)
            info['source'][overlay.name]=sha(overlay)
            info['legacyOverlay']=fields
        return anim,parts,tracks,info['source'],info
    pack=site/'lab' if c['folder']==Q/'Motion' else c['folder']/'lab'
    if (pack/(key+'.gz')).exists():
        assert gzip.decompress((pack/(key+'.gz')).read_bytes())==anim.tobytes()
    payload={path.name:sha(path),'character.glb.gz':sha(site/'character.glb.gz')}
    values={}
    for layer in ('pose','collision'):
        p=pack/(key+'-'+layer+'.gz')
        item,desc=decode(p,z['obj'],n)
        payload[p.name]=sha(p)
        for i,b in item.items():values.setdefault(i,[]).extend(b)
    return anim,None,values,payload,None
if __name__=='__main__':
    z=model.load()
    parts,tracks,meta=get_legacy(z)
    print(len(tracks),meta['objects'])
    print(len(parts),len(meta['fit']))
    (P/'legacy-fit.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
    for i in [0,160,388,575,576,672]:print(i,float(abs(fit(z['p'],parts,i)-z['p']).max()))

