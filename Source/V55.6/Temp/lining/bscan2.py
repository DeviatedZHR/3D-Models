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

for f in [171,208,215,221,85,476]:
 v,m=record(f);ts={k:build(k)for k in m};c=v['0940'];dirs=np.zeros_like(c)
 dirs[[117,121,122,123,125,126,129,131],0]=1
 dirs[[319,2244,2246,2247,277],0]=-1
 t=c+dirs*.0028
 print('frame',f,'base',chk(t,ts),flush=True)
 for a,b in ts['0943'].overlap(build('0940',t)):
  A=m['0943'][a];B=m['0940'][b]
  if set(B).intersection({pins['0940'][i] for i in A if i in pins['0940']}):continue
  print(a,b,[(j,'*' if j in pa else '',fit(t[j]))for j in B])
 for j in (230,233):
  for k in range(3):
   def check(mm):
    q=t.copy();q[j,k]+=mm*.001
    return 57 not in chk(q,ts,True)
   print('x',j,k,[d for d in [-3,-2,-1,-.5,.5,1,2,3]if check(d)])
 for ix in [[46,52,56,57,59,61,63],[104,107,108],[46,52,56,57,59,61,63,104,107,108]]:
  print('pins',sorted(set(ix)&pa),end=' ')
  for k in range(3):
   arr=[]
   for d in [-3,-2,-1,.5,1,2,3]:
    q=t.copy();q[list(set(ix)-pa),k]+=d*.001
    ar=chk(q,ts);arr.append((d,*ar[:3]))
   print('move',ix[0],k,arr)
