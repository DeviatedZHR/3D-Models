"""Compare palettes and decoded cloth channels at every runtime integer frame."""
from model import *
import subprocess,sys
scratch=P/'Scratch'
split=sys.argv[1]if len(sys.argv)>1 else 'all'
subprocess.run(['node',str(P/'concordance.mjs')]+([split] if split!='all' else []),check=True)
witness=json.loads((scratch/('witness-'+split+'.json')).read_bytes())
model=load()
for c in json.loads((M/'clips.json').read_bytes()):
    if split!='all' and c['split']!=split:continue
    id=c['id'];rec=witness[id]
    blocks=decoded(c)
    mats=matrices(c,model)
    err=rot=pos=0.
    Q=np.zeros_like(model['p'])
    with (scratch/(id+'-js.bin')).open('rb')as f:
        for i,m in enumerate(mats):
            x=np.fromfile(f,'<f4',156*16).reshape(156,4,4).transpose(0,2,1)[:,:3].astype('d')
            rot=max(rot,float(abs(x[:,:,:3]-m[:,:,:3]).max()))
            pos=max(pos,float(abs(x[:,:,3]*1000-m[:,:,3]).max()))
            lo,hi=map(int,np.fromfile(f,'<u4',2))
            Q.fill(0.)
            apply(Q,blocks.get(i,[]))
            Q.ravel()[lo:hi]-=np.fromfile(f,'<f4',hi-lo).astype('d')*1000
            err=max(err,float(np.linalg.norm(Q,axis=1).max()))
        assert not f.read()
    rec.update(maxIndependentPositionDiffMM=pos,maxIndependentRotationDiff=rot,maxIndependentResponseDiffMM=err)
    assert pos<.002 and rot<.000001 and err<.0001
    assert rec['maxRawDelta']==0 and rec['maxJointMatrixDifference']==0
    if c['split']=='dev':print(id,pos,rot,err)
(P/('bridge-'+split+'.json')).write_text(json.dumps(witness,indent=1))

