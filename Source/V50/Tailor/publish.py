"""Install locally recomputed caches, keeping the provenance of source V49 outside this project."""
import hashlib,shutil,json,gzip,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def emit(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
def crop(buf):
 n=4+int.from_bytes(buf[:4],'little')
 a,b,g=json.loads(buf[4:n]);assert (a,b)==(0,672)
 out=[];h=[]
 for tag,k,rows,c in g:
  ids=buf[n:n+c*4];n+=c*4
  sub=[(j,t) for j,t in enumerate(rows) if 18<=t<=182]
  if sub:out.append(ids);h.append([tag,k,[t for j,t in sub],c])
  for w in [6,3]:
   out.extend(buf[n+j*c*w:n+(j+1)*c*w] for j,t in sub)
   n+=len(rows)*w*c
 assert n==len(buf)
 hdr=json.dumps([a,b,h],separators=(',',':')).encode()
 return len(hdr).to_bytes(4,'little')+hdr+b''.join(out)
def install(src):
 report=json.loads((src/'report.json').read_bytes())
 dst=R/'Cache'; hashes={}
 for clip,info in report['clips'].items():
  for name,h in info['output_sha256'].items():
   assert sha(src/name)==h
   if sha(dst/name)!=h:shutil.copyfile(src/name,dst/name)
   assert sha(dst/name)==h
   hashes[name]=h
  if clip=='legacy':
   p=dst/'SolverOutput/legacy-overlay.gz'
   shutil.copyfile(p,dst/'Web/legacy-overlay.gz')
   (dst/'Web/interactive-overlay.gz').write_bytes(gzip.compress(crop(gzip.decompress(p.read_bytes())),3,mtime=0))
 print('Installed',report['frames'],list(report['clips']))
 if report['complete']:
  assert report['frames']==2611
  emit(R/'Physics/reference.json',dict(rig_sha256=sha(R/'Rig/rig156.json'),records=hashes))
  emit(R/'Validation/Physics/production50.json',report)
if __name__=='__main__':install(Path(sys.argv[1]))
