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

for f in [171,85,180,190,193,196,198,200,204,208,210,214,215,218,219,220,221,222,223,225,230,234,240,243,246,250,254,382,450,456,466,476]:
 v,m=record(f);ts={k:build(k) for k in m};c=v['0940'];dirs=np.zeros_like(c)
 dirs[[117,121,122,123,125,126,129,131],0]=2.95
 dirs[[319,2244,2246,2247,277],0]=-1.15
 dirs[230,2]=-.92
 t=c+dirs*.001
 rows=[chk(q,ts) for q in [c,t]]
 for k in [[56,59,63],[46,52,56,57,59,61,63]]:
  q=t.copy();q[k,0]+=.00128
  rows.append(chk(q,ts))
 print(f,' '.join('/'.join(str(x)for x in z[:2])for z in rows),chk(q,ts,True),'dist',fit(c[59]-c[48]),fit(c[54]-c[951]),'rest',rows[-1][2:],flush=True)
