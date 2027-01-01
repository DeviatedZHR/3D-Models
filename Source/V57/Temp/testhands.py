from pathlib import Path
exec((Path(__file__).parent/'inspectlap.py').read_text('utf8').split('def chk')[0])
s.frame_set(691);update()
v,t,a=p('0940');b,c,g=p('0972')
ii=sorted(set(k for i,j in a.overlap(g) for k in c[j]))
print('hand vertex',ii,flush=True)
print([(int(i),(b[i]*1000).round(1).tolist())for i in ii[:6]])
index=ii[len(ii)//2]
s.frame_set(354)
b,c,g=p('0972')
pt=b[index].copy();pt[0]*=-1
other=int(np.linalg.norm(b-pt,axis=1).argmin())
print('pair',index,other)
for f in [690,691,693,699,2581,2588,2600,2610,2628,2632,2640,3198,3205,3220,3250,3270,3280]:
 s.frame_set(f);update()
 v,t,a=p('0940');b,c,g=p('0972')
 print(f,[round(a.find_nearest(tuple(b[i]))[3]*1000,2)for i in (index,other)],(b[index]*1000).round(1).tolist(),flush=True)
