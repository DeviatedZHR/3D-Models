from pathlib import Path
exec(Path('V55.6/Temp/lining/checkstitch.py').read_text('utf8').split('ans=[]')[0])
v,m=record(171);rv=v;rm=m
PP={n:{j:i for i,j in matches(n,'0943')}for n in ['0938','0939','0940']}
allpins=set().union(*[set(pt) for pt in PP.values()])
print('free vertices',sorted(set(range(len(v['0943'])))-allpins))
print('v',len(v['0943']),sum(map(len,PP.values())))
for f in [171,208,221,85,37]:
 v,m=record(f);ts={k:build(k)for k in ('0940','0938','0939','0943')}
 print('frame',f)
 t=ts['0940'];ob=evaluate(obj('0943'))
 for a,b in ts['0943'].overlap(t):
  A=m['0943'][a];B=m['0940'][b]
  if set(B).intersection({PP['0940'][i] for i in A if i in PP['0940']}):continue
  print('hit',a,[(p,PP['0940'].get(p,'S' if p in allpins else '*'))for p in A],b,B)
  if f in (171,208):
   for i in A:
    p=v['0943'][i];q,N,j,d=t.find_nearest(p.tolist())
    print(i,fit(rv['0943'][i]),fit(p),fit(p-np.array(q)),np.round(N,2),np.round(ob.data.vertices[i].normal,2))
