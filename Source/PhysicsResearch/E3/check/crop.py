"""Quantify cropped-window reconstruction drift with the SAME input bone stream.
Run on the combined A/B packets, or use --input scratchA before B exists.
"""
from readback import *
def measure(folder):
    info=scene();z,q,ranges,_,_=info
    obj=z['obj'];n=len(obj)
    out=[]
    for k,win in WINDOWS.items():
        d=dict(np.load(record(folder/(k+'.npz')),allow_pickle=False))
        frames=np.concatenate([np.arange(c-4,c+5)for c in win])
        assert np.array_equal(d['frames'],frames)
        orig,tracks,D=frozen(info,k)
        assert np.array_equal(d['anim_orig'],orig[frames-1])
        ix,dx=validate_pair(d,'A','',n)
        parts=[]
        for key,r in ranges.items():
            sel,vec=validate_pair(d,'A',key,r.stop-r.start)
            parts.append((sel+r.start,vec))
        count=len(q[0])
        for i,f in enumerate(frames):
            v=np.zeros((n,3));b=np.zeros((count,3))
            qa.model.apply(v,tracks.get(f-1,[]));qa.shape(b,D,f-1)
            v[ix]-=dx[i]*.01
            for sel,vec in parts:b[sel]-=vec[i]*.01
            mag=norm(v,axis=1)
            winner=np.argmax(mag)
            key=obj[winner]
            row=dict(clip=k,frame=int(f),center=win[i//9],max_mm=mag[winner],object=key,global_vertex=winner,local_vertex=winner-np.flatnonzero(obj==key)[0],
                    n_moved_gt1=int((mag>1).sum()),n_moved_gt0_01=int((mag>.01).sum()),rms_mm=np.mean(mag**2)**.5,
                    body_mm=norm(b[ranges['body']],axis=1).max(),shorts_mm=norm(b[ranges['shorts']],axis=1).max())
            for j in [937,938,939,940,941,942,943,944,946,947,948,949,950,951,952,953,955,956,959,960]:
                row['max_'+str(j)]=mag[obj==j].max(initial=0)
            out.append(row)
    fingerprint()
    return out
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--input',default='data');ap.add_argument('--out',default='audit')
    a=ap.parse_args()
    src=P.parent/a.input;target=P/a.out/'crop.csv'
    assert src.resolve().parent==P.parent and target.resolve().parent.parent==P and target.parent.is_dir() and not target.exists()
    rows=measure(src)
    write(target,rows)
    print('E0-A',max(rows,key=lambda x:x['max_mm']))
    print('Body and shorts',max(max(r['body_mm'],r['shorts_mm']) for r in rows))
