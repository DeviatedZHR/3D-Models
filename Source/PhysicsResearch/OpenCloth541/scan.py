exec(open(str(__file__).replace('scan.py','inspect_proxy.py'),encoding='utf-8').read().split('P={')[0])
for j in range(13):
 a=np.load(T/f'opt{j}.npz')
 p=a['p'];f=a['f'];r=[]
 for v in p:
  b=tree(v,f);r.append(hits(b,b,f))
 print(j,len(p[0]),r)
 if j==5:
  print([(f[x],f[y],p[0,f[x]].mean(axis=0).round(1))for x,y in b.overlap(b) if x<y and not set(f[x])&set(f[y])][:4])