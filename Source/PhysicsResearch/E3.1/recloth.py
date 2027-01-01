"""One full call per take and variant. Never write native packets or touch the motion library."""
from base import *
def run(c,label):
 assert label in ('C','C1')
 stem=f'{c}_{label}';h=refs(c);orig=motion(c)
 z=json.loads((P/'baseline'/f'{c}.json').read_bytes())
 assert z['refs']==h and z['ok']
 src=P/'ik'/(stem+'.npz');anim=np.load(src)['anim']
 fixed=list(range(37))+[63]+list(range(90,156))
 assert np.array_equal(orig[:,fixed],anim[:,fixed]) and anim.shape==orig.shape
 t=time.perf_counter()
 body=drive.body_delta(anim)
 raw,p,q,caps,m,cost=build.calc(anim,24,plane=json.loads((V/'Physics/props.json').read_bytes()).get(c))
 dur=time.perf_counter()-t
 b=sparse(body,p,q)
 data=dict(frames=np.arange(1,len(orig)+1),anim=anim,anim_orig=orig,version=label)
 if label=='C':
  with np.load(P/'local'/f'{c}_A.npz')as f:data.update({'A_'+k:f[k]for k in f.files})
 data.update({'B_'+k:v for k,v in b.items()})
 dest=P/'pack'/(stem+'.npz');savez(dest,**data)
 assert h==refs(c)
 out=dict(core_s=dur,elapsed_s=time.perf_counter()-t,candidate=label,clip=c,bytes=dest.stat().st_size,ik=sha(src),sha=sha(dest),cost=cost,objects=sorted(p),plane_change_mm=1000*np.max(abs(m['estimated_seat_plane']-np.asarray(z['plane']))),contact_change=np.max(abs(m['seat_contact']-np.asarray(z['engaged']))))
 write(dest.with_suffix('.json'),out)
 print(stem,'baked',out,flush=True)
if __name__=='__main__':run(*sys.argv[1:])
