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

for f in [171,208,221,85,382,215,200,445,471,476]:
 v,m=record(f);ts={k:build(k) for k in m}
 c=v['0940'];dirs=np.zeros_like(c)
 dirs[[117,121,122,123,125,126,129,131],0]=1
 dirs[[319,2244,2246,2247,277],0]=-1
 print('frame',f,'base',chk(c,ts),flush=True)
 for d in [1,2,3,4,5,7,9]:
  t=c+dirs*.001*d
  print(d,chk(t,ts),chk(t,ts,True),flush=True)
