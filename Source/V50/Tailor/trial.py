"""Quick preview on V50 production development packets before rebuilding production from bones."""
from baseline import *
from engine import guard50,build
from publish import crop
def decode(p,n):
 part=np.zeros(len(xyz),int);d={}
 for k in meta['objs']:part[sel(int(k[-4:]))]=int(k[-4:])
 rows,fields=legacy_input.decode(p,part,n)
 for _,name,_,_ in fields:
  k=int(name[-4:]);d[k]=np.zeros((n,len(xyz[sel(k)]),3))
 for row,items in rows.items():
  for i,x in items:
   k=part[i[0]];d[k][row,i-sel(k).start]+=x*.00001
 return d
def tryit(clip):
 src=Path('Temp/run50');dest=Path('Cache')
 a=readtrack(clip);n=len(a);r,b=matrices(a)
 if clip=='legacy':
  buf='legacy-overlay.gz'
  out=decode(src/'SolverOutput'/buf,n)
  z=legacy(a,src/'SolverOutput')
  posed={k:z[k][2]for k in (938,939)}
  pairs=guard50.gain
  for k in (959,960):posed[k]=skin(r,b,k)
 else:
  buf=clip+'-collision.gz'
  out=decode(src/'SolverOutput'/buf,n)
  pose=decode(src/'SolverOutput'/(clip+'-pose.gz'),n)
  posed={k:skin(r,b,k)+pose.get(k,0.) for k in out}
 guard50.add(a,posed,out,src/'Anatomy/Delta'/(clip+'.npz'))
 build.packet('pose' if clip=='legacy' else 'collision',posed,out,n,dest/'SolverOutput'/buf)
 if clip=='legacy':
  (dest/'Web'/buf).write_bytes((dest/'SolverOutput'/buf).read_bytes())
  (dest/'Web/interactive-overlay.gz').write_bytes(gzip.compress(crop(gzip.decompress((dest/'Web'/buf).read_bytes())),3,mtime=0))
 print(clip,flush=True)
if __name__=='__main__':
 import sys
 for clip in sys.argv[1:]:tryit(clip)

