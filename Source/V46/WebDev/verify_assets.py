"""Check static V45 asset preservation and the V46 offline stream bytes against the HTTP files."""
from pathlib import Path
import hashlib,json,base64,argparse,gzip
here=Path(__file__).resolve().parent
site=here.parent/'Site'
assets=site/'assets'
def digest(b):return hashlib.sha256(b).hexdigest()
def check(original=None):
    v45={}
    if original:
        src=Path(original)/'assets'
        for path in [*sorted(src.glob('*')),*sorted((src/'lab').glob('*'))]:
            if not path.is_file():continue
            rel=('v45/' if path.parent.name=='lab' else '')+path.name
            old=path.read_bytes()
            assert old==(assets/rel).read_bytes(),rel
            v45[rel]=digest(old)
    else:
        v45=json.loads((here/'asset_checks.json').read_bytes())['v45']
        for rel,expected in v45.items():assert digest((assets/rel).read_bytes())==expected,rel
    standalone={}
    for group in ['lab','v45','cross']:
        for file in sorted((site/'offline'/group).glob('*.js')):
            wrapper=file.read_text('utf8')
            data=json.loads(wrapper.removeprefix('Object.assign(globalThis.KFiles??={},').removesuffix(');'))
            rel=group+'/'+file.name[:-3]
            [name]=data
            assert name==(rel if group!='lab' else file.name[:-3])
            payload=base64.b64decode(data[name],validate=True)
            assert payload==(assets/rel).read_bytes(),rel
            standalone[rel]=digest(payload)
    for group,count in [('lab',9),('cross',4)]:
        manifest=group+'/clips.json'
        assert manifest in standalone
        clips=json.loads((assets/manifest).read_bytes())
        assert len(clips)==count
        for c in clips:
            k=c['id']
            for suffix in ['']+['-'+v for v in ['caps','pose','collision']]:
                name=group+'/'+k+suffix+'.gz'
                assert name in standalone
            assert digest(gzip.decompress((assets/group/(k+'.gz')).read_bytes()))==c['sha256']
            if group=='lab':
                for key in ['caps','pose','collision']:
                    name=k+'-'+key+'.gz'
                    expected=v45['v45/'+name]
                    assert standalone[('v45/' if key in c['reference'] else 'lab/')+name]==expected
    body=json.loads((here/'body_receipt.json').read_bytes())
    assert digest((assets/'support.gz').read_bytes())==body['compressed_sha256']
    result={'v45':v45,'standalone':standalone,'body':body}
    if original:
        (here/'asset_checks.json').write_text(json.dumps(result,indent=2),'utf8')
    else:assert json.loads((here/'asset_checks.json').read_bytes())==result
    print('Verified',len(v45),'V45 assets,',len(standalone),'standalone records and the V46 support stream')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--v45-site',type=Path,help='Create baseline hashes from the original Site directory')
    check(cli.parse_args().v45_site)

