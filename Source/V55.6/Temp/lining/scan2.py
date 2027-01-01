from pathlib import Path
exec(Path('V55.6/Temp/lining/scan.py').read_text('utf8').split('for f in [171')[0])
for f in [171,85,215,382,450,459,466,476]:
 v,m=record(f);ts={k:build(k) for k in m}
 c=v['0940']
 def calc(dx,dy,pr=False):
  move=(w[:,0]*dx)[:,None]*[-1,.32,0]+(w[:,1]*dy)[:,None]*[0,-1,0]
  tt=build('0940',c+move*.001)
  if pr:
   selfix=sorted({j for a,b in tt.overlap(tt) if a<b and not set(m['0940'][a]).intersection(m['0940'][b]) for j in m['0940'][a]+m['0940'][b]})
   ix=sorted({j for k,q in tt.overlap(ts['dress']) for j in m['0940'][k]})
   print('dress',ix,'self',selfix,flush=True)
   if f in [171,215,476]:print('selfcoords',[(i,fit(rest[i]),fit(c[i]))for i in selfix])
  return [len(tt.overlap(ts[n]))for n in ('0972','dress')]+[selftest('0940',tt)]
 rows=[calc(q,p,pr) for q,p,pr in [(0,0,False),(6,0,False),(6,.25,False),(6,.5,False),(6,.75,False),(6,1,False),(6,1.5,False),(6,2,True)]]
 print(f,' '.join('/'.join(map(str,z))for z in rows),flush=True)
