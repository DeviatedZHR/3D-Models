"""Verify references, offline mirrors, and V48 geometry and motion layout independently."""
from pathlib import Path
import hashlib,json,base64,argparse,gzip,struct,re
here=Path(__file__).resolve().parent
site=here.parent/'Site'
assets=site/'assets'
def digest(b):return hashlib.sha256(b).hexdigest()
def check(write=False):
    baseline={}
    receipt=here/'asset_checks48.json'
    original=None
    if original:
        old=original/'assets'
        for file in old.glob('*'):
            if file.is_file():baseline[file.name]=digest(file.read_bytes())
        for folder in ('lab','cross'):
            for f in (old/folder).glob('*.gz'):
                suffix='v46' if f.name.endswith(('-caps.gz','-pose.gz','-collision.gz')) else folder
                baseline[suffix+'/'+f.name]=digest(f.read_bytes())
    else:baseline=json.loads((here/'asset_checks.json').read_bytes())['baseline']
    for name,want in baseline.items():
        got=(assets/name).read_bytes()
        if name.startswith(('lab/','cross/')):continue
        assert digest(got)==want,name
    frozen={v['id']:v for v in json.loads((assets/'v46/clips.json').read_bytes())}
    assert len(frozen)==13
    seen={}
    def unpack(f):
        raw=json.loads(f.read_text('utf8').removeprefix('Object.assign(globalThis.KFiles??={},').removesuffix(');'))
        for key,text in raw.items():
            rel=('lab/'+key) if f.parent.name=='lab' else key
            original=site/'src'/key if key.endswith('.glsl') else assets/rel
            b=base64.b64decode(text,validate=True)
            assert b==original.read_bytes(),rel
            seen[rel]=digest(b)
    for tag in ('core','interactive','full','legacy','faces','hd'):
        unpack(site/'offline'/(tag+'.js'))
    report=json.loads((here/'mesh48.json').read_bytes())
    ref=json.loads((here/'original47.json').read_bytes())
    for name,h in ref['files'].items():assert digest((assets/'v47'/name).read_bytes())==h
    assert digest((assets/'anatomy.gz').read_bytes())==ref['model']
    for d in ['v46','v47']:
        for f in (site/'offline'/d).glob('*.js'):unpack(f)
    old={row['id']:row for row in json.loads((assets/'v47/clips.json').read_bytes())}
    raw=gzip.decompress((assets/'anatomy.gz').read_bytes())
    assert raw[:4]==b'KFB7' and int.from_bytes(raw[4:8],'little')==156
    key=raw[8:24]
    assert key.hex()==report['layout'] and digest(raw[24:])[:32]==key.hex()
    def delta(blob,frames):
        b=gzip.decompress(blob)
        assert b[:4]==b'KFD7' and b[16:32]==key
        nf,na,nb=struct.unpack_from('<3I',b,4)
        assert nf==frames
        pos=32
        for n,obj in zip((na,nb),('body','shorts')):
            idx=struct.unpack_from('<%dI'%n,b,pos)
            assert len(set(idx))==n and max(idx,default=-1)<report['objects'][obj]['vertices']
            pos=(pos+4*n+6*nf*n+3)&~3
        assert pos==len(b)
    delta((assets/'legacy-body.gz').read_bytes(),673)
    delta((assets/'interactive-body.gz').read_bytes(),165)
    ids={}
    for group,count in [('lab',9),('cross',4),('moves',4),('trial',None)]:
        for f in (site/'offline'/group).glob('*.js'):unpack(f)
        clips=json.loads((assets/group/'clips.json').read_bytes());assert (count==None and len(clips)>=2)or len(clips)==count
        for c in clips:
            tag=c['id'];n=c['frames']
            assert tag not in ids and c['parts']==['caps','pose','collision','body']
            ids[tag]=n
            data=gzip.decompress((assets/group/(tag+'.gz')).read_bytes())
            assert digest(data)==c['sha256'] and len(data)==n*156*7*4
            delta((assets/group/(tag+'-body.gz')).read_bytes(),n)
            for part in c['parts']:
                file=tag+'-'+part+'.gz';path=group+'/'+file
                assert path in seen,path
                if part!='body':assert seen[path]==digest((here.parent/'SolverOutput'/file).read_bytes()),path
                if tag in old:
                    assert c['sha256']==old[tag]['sha256']
                    rel='v47/'+file if part in c['before']else path
                    assert seen[rel]==ref['files'][file],rel
                if tag in frozen and part!='body':
                    assert c['sha256']==frozen[tag]['sha256']
                    if part in c['reference']:unpack(site/'offline/v46'/(file+'.js'))
                    path='v46/'+file if part in c['reference'] else path
                    assert seen[path]==baseline['v46/'+file]
    meta=json.loads((assets/'full.json').read_bytes())
    assert len(meta['rig'])==156 and len(meta['fitNames'])==366
    replaced=[v for v in meta['fitNames']if re.match(r'^Game_(0559|0844|0848|0849|0850)_',v)]
    assert len(replaced)==82
    assert set(old)<=set(ids) and {'wrist','overhead'}<=set(ids)
    assert digest((assets/'legacy-overlay.gz').read_bytes())==digest((here.parent/'SolverOutput/legacy-overlay.gz').read_bytes())
    result=dict(baseline=baseline,offline=seen,layout=key.hex(),samples=ids,removedLegacyFit=replaced)
    if write:receipt.write_text(json.dumps(result,indent=1),'utf8')
    else:assert json.loads(receipt.read_bytes())==result
    print('Checked V46',len(baseline),'assets, V47',len(ref['files']),'payloads, V48',len(seen),'mirrors,',len(ids),'tracks,',sum(ids.values()),'+ 673 samples')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    check(parser.parse_args().write)
