import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
exec((Path(__file__).parent/'fit.py').read_text(encoding='utf8').split('js={}')[0])
for w in [55,35]:
 a={k:(slide(t,.8 if k=='body' else 1.,w) if k in ['inner','body'] else t)for k,t in p.items()}
 tree={k:triangles(t)for k,t in a.items()}
 for i,j in [('body','coat'),('inner','coat'),('inner','lapel')]:
  ids=np.array(tree[i][1].overlap(tree[j][1]))
  A,B=a[i][ids[:,0]],a[j][ids[:,1]]
  lo=(np.maximum(A.min(1),B.min(1))).min(0)
  hi=(np.minimum(A.max(1),B.max(1))).max(0)
  print(i,j,w,len(A),lo.round(1),hi.round(1))
 for z in [1323.,1314.,1300.]:
  print('z',z)
  for k in ['body','inner','lapel','coat']:
   for pp in [p,a] if k in ['body','inner']else [p]:
    print(k,['%.1f'%b[0] if b else '-'for x in [0,10,20,25,30,40,50]for b in [depths(cut(pp[k],0,x),2,z)]])

