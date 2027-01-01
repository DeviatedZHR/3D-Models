"""Independent, read-only resource, motion and image tests; pass --record to store a receipt."""
import sys,gzip,hashlib,json,struct
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[1]
def load(f):return json.loads((root/f).read_bytes())
def record(f,x):
    if '--record' in sys.argv:
        p=root/'Validation'/f
        p.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
def digest(b):return hashlib.sha256(b).hexdigest()
table=load('Motion/catalog.json')
rig=load('Rig/rig156.json')
assert len(rig)==len(set(b['name'] for b in rig))==156 and all(-1<=b['parent']<i for i,b in enumerate(rig))
assert table['rig_sha256']==digest((root/'Rig/rig156.json').read_bytes())
stream=gzip.decompress((root/'Model/Web/character-static.glb.gz').read_bytes())
sig,version,size,n=struct.unpack_from('<4sIII',stream)
assert (sig,version,size)==(b'glTF',2,len(stream))
glb=json.loads(stream[20:20+n]);assert not glb.get('animations')
meta=load('Model/Web/static-full.json')
assert digest(stream)==meta['assetHash']==load('Model/Web/static-model.json')['assetHash'] and meta['rig']==rig
assert len(glb['skins'][0]['joints'])==len(rig)
files=load('Runtime/routes.json')
def inflate(asset):
    return gzip.decompress((root/files[asset]).read_bytes())
proof={}
stride=156*7*4
for c in table['clips']:
    name=c['id'];frames=c['frames'];f=root/c['path'];raw=f.read_bytes()
    a=np.frombuffer(raw,'<f4').reshape(frames,156,7)
    assert np.all(np.isfinite(a)) and len(raw)==frames*stride and digest(raw)==c['sha256']
    err=np.max(abs(np.linalg.norm(a[:,:,:4],axis=2)-1))
    assert err<1e-4 and sum(t-s+1 for s,t in c['timeline'])==frames
    if name=='legacy':
        assert raw==inflate('full.gz')[:576*stride]+inflate('turn.gz')[24*stride:121*stride]
        assert raw[18*stride:183*stride]==inflate('motion.gz')[:165*stride]
    else:
        assert raw==inflate(c['group']+'/'+name+'.gz')
        ctrl=root/'Motion/Controls'/(name+'.npz')
        with np.load(ctrl,allow_pickle=False) as d:
            assert d['quat'].shape[0]==frames==d['pos'].shape[0]
        assert load('Validation/Blender/game-'+name+'-stream.json')['all_match']
    proof[name]={'frames':frames,'max_quaternion_length_error':float(err),'sha256':digest(raw)}
for role in ('master','game'):
    result=load('Validation/Blender/'+role+'-all.json')
    assert result['frames']==2611 and result['all_match'] and not result['item_differences']
    assert all(not v['different'] for v in result['mesh_shots'].values()) and len(result['mesh_shots'])==11
assert sum(c['frames'] for c in proof.values())==2611
record('tracks.json',proof)
p=root/'Temp/RetargetBack/verifyBack.bin'
if p.is_file():
    assert p.read_bytes()==(root/'Motion/Clips/back.bin').read_bytes()
    record('retarget.json',dict(receipt=json.loads((p.parent/'receipt.json').read_bytes()),reference=proof['back'],equal=True))
deltas=[]
for f in sorted((root/'Validation/Cycles').glob('source-*.png')):
    g=f.with_name(f.name.replace('source-','split-'))
    a,b=[cv2.imdecode(np.fromfile(z,np.uint8),cv2.IMREAD_UNCHANGED) for z in (f,g)]
    assert a.shape==b.shape==(654,540,4) and np.count_nonzero(a[:,:,3])>4000
    delta=cv2.absdiff(a,b)
    deltas.append(dict(pair=g.stem[6:],pixels=a.shape[0]*a.shape[1],rgba_sha256=digest(a.tobytes()),
                       different_pixels=int(np.any(delta!=0,axis=2).sum()),max_channel_delta=int(delta.max())))
assert len(deltas)==8 and not any(d['max_channel_delta'] for d in deltas)
record('Cycles/summary.json',deltas)
print('PASS: static web mesh, 156 joints, 2611 motion samples, 20 native streams, both Blender replays and 8 decoded Cycles pairs.')
