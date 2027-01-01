from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
for f in [354,570,651,653,666,678,701,741,752,753,754,756]:
 sample(f)
 p,t=surface('Dress');q,h=surface('0940');a,b=surface('0972');c=bvh(p,t)
 matches=c.overlap(bvh(q,h))
 print(f,len(matches),np.round(p[t[[j for j,k in matches]]].mean((0,1))*1000,2) if matches else '',end=' ')
 if f==753:
  print('thigh',a[[6288,6080]].mean(0),p[t[16101]])
  for dx in [-.003,-.001,0,.001,.003,.006]:
   u=p.copy();m=(p[:,2]>.85)&(p[:,2]<.96)&(p[:,0]<-.1)&(p[:,1]>.055);u[m,0]-=dx
   ix=bvh(u,t).overlap(bvh(a,b));print(dx,len([i for i,j in ix if m[t[i]].any()]),end=' ')
 print()
 if f in [354,701,741]:
  for n in ['右肩','右腕','右ひじ','右手首','右中指１','右中指３']:
   print(n,coords(src.pose.bones[n].head),end=' ')
  print()
