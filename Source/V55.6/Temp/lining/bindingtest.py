from pathlib import Path
exec(Path('V55.6/Temp/lining/checkstitch.py').read_text('utf8').split('ans=[]')[0])
v,m=record(171);rv=v;rm=m
pins={n:{j:i for i,j in matches(n,'0943')}for n in ['0938','0939','0940']};pa=set(pins['0940'].values())
for f in [171,208,221]:
 v,m=record(f)
 for i in sorted({k for t in m['0940'] if set(t).intersection({117,121,122,123,125,126,129,131,132}) for k in t}):
  print(i,'*' if i in pa else '',fit(v['0940'][i]))
 if f==171:
  print([p for p in m['0940'] if set(p).intersection({117,121,122,123,125,126,129,131,132})])
  for i in sorted({k for t in m['0940'] if set(t).intersection({319,2244,2246,230,233,234}) for k in t}):
   print(i,'*' if i in pa else '',fit(v['0940'][i]))
 print('f',f,flush=True)
