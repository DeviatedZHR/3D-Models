from pathlib import Path
exec(Path('V55.6/Temp/lining/checkstitch.py').read_text('utf8').split('ans=[]')[0])
v,m=record(171);rv=v;rm=m
pins={n:{j:i for i,j in matches(n,'0943')}for n in ['0938','0939','0940']};pa=set(pins['0940'].values())
def chk(c,ts,extra=False):
 tt=build('0940',c);hits=[]
 for a,b in ts['0943'].overlap(tt):
  A=m['0943'][a];B=m['0940'][b]
  if set(B).intersection({pins['0940'][i] for i in A if i in pins['0940']}):continue
  hits.append(a)
 if extra:return hits
 return [len(hits),selftest('0940',tt)]+[len(tt.overlap(ts[k]))for k in ['0939','0938','0972','dress']]

exec(tool('binding556'));binding556(s)
from mathutils.geometry import intersect_ray_tri
for f in [171,200,214,215,470,480,495]:
 v,m=record(f);ts={k:build(k)for k in m}
 A=m['0943'][23];B=m['0940'][128]
 print(f,'A',[(j,pins['0940'].get(j),fit(v['0943'][j])) for j in A], 'B',[(j,fit(v['0940'][j]))for j in B])
 for j,k in zip(B,(B[1],B[2],B[0])):
  a=Vector(v['0940'][j]);b=Vector(v['0940'][k])
  for i in [1,2]:
   t=intersect_ray_tri(*[Vector(v['0943'][k])for k in (A[0],A[i],A[i+1])],b-a,a,True)
   if t and (t-a).length <(b-a).length: print('intersect edge',j,k,round(1000*(t-a).length,3))
