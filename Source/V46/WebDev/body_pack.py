"""Lossless KFS6 little-endian support mesh export. No rounding of positions or weights."""
from pathlib import Path
import numpy as np
import gzip,hashlib,json
here=Path(__file__).resolve().parent
def pack():
    src=here.parent/'Body/support.npz'
    dest=here.parent/'Site/assets/support.gz'
    data=np.load(src,allow_pickle=False)
    pos=data['pos'].astype('<f4')
    faces=data['faces'].astype('<u4')
    ids=data['ids'].astype('u1')
    weights=data['weights'].astype('<f4')
    region=data['region'].astype('u1').reshape(-1)
    n=len(pos);m=len(faces)
    assert pos.shape==(n,3) and faces.shape==(m,3)
    assert weights.shape==ids.shape==(n,4) and region.shape==(n,)
    assert faces.max()<n and np.isfinite(pos).all() and np.isfinite(weights).all()
    assert ids.max()<156 and weights.min()>=0 and np.abs(weights.sum(axis=1)-1).max()<1e-5
    assert region.min()>=1 and region.max()<=6
    raw=b'KFS6'+np.array([n,m,156],dtype='<u4').tobytes()+b''.join(a.tobytes() for a in [pos,faces,ids,weights,region])
    comp=gzip.compress(raw,6,mtime=0)
    assert gzip.decompress(comp)==raw and len(raw)==16+33*n+12*m
    if not dest.is_file() or dest.read_bytes()!=comp:dest.write_bytes(comp)
    receipt=dict(vertices=n,triangles=m,regions=np.bincount(region,minlength=7).tolist()[1:],weightError=float(np.abs(weights.sum(axis=1)-1).max()),
                 rawBytes=len(raw),zipBytes=len(comp),sha256=hashlib.sha256(src.read_bytes()).hexdigest(),compressed_sha256=hashlib.sha256(comp).hexdigest())
    (here/'body_receipt.json').write_text(json.dumps(receipt,indent=2),'utf8')
    print('KFS6',receipt)
if __name__=='__main__':pack()
