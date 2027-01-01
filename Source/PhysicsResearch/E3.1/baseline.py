"""Recreate V49 native body/pose/collision/caps bytes in memory only, compare frozen."""
from base import *
class Sink:
 def write_bytes(self,v):self.v=v
def compare(name,b,ref):
 g=ref.read_bytes();a=gzip.decompress(b);u=gzip.decompress(g)
 return dict(file_identical=b==g,payload_identical=a==u,bytes=len(g),payload_bytes=len(a),file_sha256=hashlib.sha256(b).hexdigest(),payload_sha256=hashlib.sha256(a).hexdigest(),frozen_payload=hashlib.sha256(u).hexdigest(),diff_bytes=(np.count_nonzero(np.frombuffer(a,'u1')!=np.frombuffer(u,'u1')) if len(a)==len(u) else None))
def run(c):
 s=refs(c);orig=motion(c)
 t=time.perf_counter();print(c,len(orig),'A',flush=True)
 body=drive.body_delta(orig)
 buf=io.BytesIO();np.savez_compressed(buf,**body)
 f=V/'Cache/Anatomy/Delta'/(c+'.npz');d=np.load(f)
 check={k:dict(shape=x.shape,dtype=str(x.dtype),identical=x.dtype==d[k].dtype and x.shape==d[k].shape and x.tobytes()==d[k].tobytes())for k,x in body.items()}
 result=dict(body=dict(file_identical=buf.getvalue()==f.read_bytes(),payload_identical=set(d.files)==set(body) and all(x['identical'] for x in check.values()),arrays=check))
 print('body',result['body'],flush=True)
 raw,p,q,caps,m,cost=build.calc(orig,24,plane=json.loads((V/'Physics/props.json').read_bytes()).get(c))
 elapsed=time.perf_counter()-t
 for name in ['caps','pose','collision']:
  sink=Sink()
  if name=='caps':sink.v=build.compress(caps.tobytes())
  elif name=='pose':build.packet(name,raw,p,len(orig),sink)
  else:build.packet(name,{k:raw[k]+p[k]for k in p},q,len(orig),sink)
  result[name]=compare(name,sink.v,V/'Cache/SolverOutput'/f'{c}-{name}.gz')
  print(name,result[name],flush=True)
 assert s==refs(c)
 ok=all(v['payload_identical']for v in result.values())
 out=P/'baseline'
 write(out/(c+'.json'),dict(clip=c,frames=len(orig),checks=result,ok=ok,core_s=elapsed,elapsed_s=time.perf_counter()-t,timing_ms=cost,plane=m['estimated_seat_plane'],engaged=m['seat_contact'],refs=s))
 assert ok
 # transient compressed arrays only used in the matching viewer packet
 savez(P/'local'/(c+'_A.npz'),**sparse(body,p,q))
if __name__=='__main__':run(sys.argv[1])
