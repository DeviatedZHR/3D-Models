"""Separate the bundled 165-frame fallback from the calibrated GLB. Never drop a referenced view."""
from import_v48 import ROOT, SRC, write, save
import struct,gzip,json,hashlib
def split():
    w=SRC/'Site/assets'
    data=gzip.decompress((w/'character.glb.gz').read_bytes())
    size=int.from_bytes(data[12:16],'little')
    meta=json.loads(data[20:20+size]);arrays=data[28+size:]
    a=meta.pop('animations')
    assert len(a)==1 and len(a[0]['channels'])==312
    n=meta['skins'][0]['inverseBindMatrices']+1
    streams={q[k] for q in a[0]['samplers'] for k in ('input','output')}
    assert streams==set(range(n,len(meta['accessors'])))
    for obj in meta['meshes']:
        for shape in obj['primitives']:
            assert max(shape['indices'],*shape['attributes'].values())<n
            assert not shape.get('targets')
    meta['accessors']=meta['accessors'][:n]
    views=max(i['bufferView'] for i in meta['accessors'])+1
    limit=meta['bufferViews'][views]['byteOffset']
    meta['bufferViews']=meta['bufferViews'][:views]
    assert len(meta['skins'][0]['joints'])==156 and limit%4==0
    assert all(z.get('byteOffset',0)+z['byteLength']<=limit for z in meta['bufferViews'])
    meta['buffers'][0]['byteLength']=limit
    hdr=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode()
    hdr+=b' '*(-len(hdr)%4)
    raw=struct.pack('<4sIII4s',b'glTF',2,28+len(hdr)+limit,len(hdr),b'JSON')+hdr+struct.pack('<I4s',limit,b'BIN\0')+arrays[:limit]
    h=hashlib.sha256(raw).hexdigest()
    write('Model/Web/character-static.glb.gz',gzip.compress(raw,compresslevel=6,mtime=0))
    for name in ('model.json','full.json'):
        m=json.loads((w/name).read_bytes())
        m['assetHash']=h
        save('Model/Web/static-'+name,m)
    save('Validation/static-web.json',{'glb_raw_sha256':h,'removed_clip':a[0]['name'],'removed_channels':len(a[0]['channels']),'joints':156,'retained_bytes':limit,'unchanged_mesh_and_skin':raw[-limit:]==arrays[:limit]})
if __name__=='__main__':split()
