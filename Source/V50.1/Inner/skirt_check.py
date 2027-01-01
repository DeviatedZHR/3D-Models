"""Closed-body confirmation beyond a single 0946 vertex. Unit m input, mm output.
Sample face 417 on a triangular 27-segment lattice of 406 points, edges included."""
from basis import *
from pathlib import Path
import csv,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from geometry import gap,intersections
D=Path(__file__).resolve().parent
lattice=np.array([(a,b,27-a-b)for a in range(28)for b in range(28-a)])/27
assert len(lattice)==406 and np.array_equal(t[417],[264,261,259])
def stats(V,Q,label,clip,index):
 s=dict(clip=clip,index=index,stage=label)
 samples=lattice@Q[t[417]]
 G=gap(V,np.vstack([Q,samples]))
 for key,u in [('apron',G[:-406]),('f417',G[-406:])]:
  signed=u[:,0]; overlap=np.abs(u[:,1])>1
  s[key+'_n']=len(u);s[key+'_ambiguous']=int(overlap.sum())
  s[key+'_over2mm']=int(((signed<-2.)&~overlap).sum())
  s[key+'_min_mm']=float(np.min(signed[~overlap]))if not np.all(overlap)else None
 trip=intersections(946,Q,np.ones(len(Q),bool))
 s['self_pairs']=trip[0];s['self_mm']=trip[1]
 for h in [264,2330,96,1686,2004]:
  s[str(h)+'_mm']=G[h,0];s[str(h)+'_wn']=G[h,1]
 return s
def main(src,name):
 out=[]
 for path in sorted(src.glob('*-[0-9][0-9][0-9].npz')):
  clip,i=path.stem.split('-');index=int(i)
  if clip not in ('seat','bend','happy'):continue
  with np.load(path) as data:
   for tag in ['oldraw','oldpose','oldfinal','raw','pose','final']:
    V=data[tag+'972'].astype(float);Q=data[tag][sk.sel(946)].astype(float)
    q=stats(V,Q,tag,clip,index)
    if clip=='seat' and index==107:
     d,wn,_=query(Q[[264]]*1000,V*1000)[0]
     if abs(wn)<=1.001:assert abs(q['264_mm']-d)<.001
     print(clip,index,tag,round(d,4),q['f417_over2mm'],q['f417_ambiguous'],q['self_pairs'])
    out.append(q)
 if not out:raise ValueError('No matching frames')
 with (D/name).open('w',newline='',encoding='utf-8-sig')as f:
  w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('folder',nargs='?',default='Frames')
 p.add_argument('--name',default='skirt.csv')
 args=p.parse_args();main(D.parent/args.folder,args.name)

