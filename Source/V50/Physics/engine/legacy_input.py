"""Decode historical morph curves and contact offsets without authoring-time diagnostics."""
from pathlib import Path
import gzip,json
import numpy as np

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

def read(anim):
    project=Path(__file__).resolve().parents[2]
    web=project/'Cache/Web'
    motion=project/'Motion/Clips'
    assets=project/'Model/Web'
    main=json.loads((assets/'static-full.json').read_bytes())
    turn=json.loads((assets/'turn.json').read_bytes())
    full=gzip.decompress((motion/'full.gz').read_bytes())
    second=gzip.decompress((motion/'turn.gz').read_bytes())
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
    if not np.array_equal(np.concatenate((initial,extra)),anim):
        raise ValueError("The 673 historical frames require the original Fit and contact curves")
    obj=np.full(main['n'],-1,int)
    for key,(start,n) in main['objs'].items():
        obj[start:start+n]=int(key.removeprefix('Game_'))
    assert obj.min()>=0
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
    first,fields=decode(web/'full-contact.gz',obj,576)
    later,tags=decode(web/'turn-contact.gz',obj,97,576)
    return blocks,{**first,**later}
