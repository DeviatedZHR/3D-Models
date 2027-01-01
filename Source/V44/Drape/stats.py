import pandas as pd,sys
a=[]
names=['ref']+sys.argv[1:]
for n in names:
 r=pd.read_csv('Scratch/'+n+'_hits.csv',index_col='frame')
 d={}
 for key,idx in {'handL':[848],'handR':[844],'sleeves':[938,939],'cuff':[941,942],'legs':[849],'pants':[850],'metal':[938,939,941,942]}.items():
  sel=[f'{i}_{j}' for i in idx for j in ([951,952,953]if key=='metal' else [940,944,946])]
  d[key]=r[sel].sum(axis=1)
 a.append(pd.DataFrame(d))
for subset in [slice(None),slice(1301,1397),slice(1057,1065),slice(1182,1192)]:
 print(subset)
 for n,r in zip(names,a):
  t=r.loc[subset]
  print(n,(t>0).sum().values,t.sum().values)
print('details')
for n,r in zip(names,a):
 print(n,r.loc[[790,793,796,893,1057,1058,1059,1061,1065,1192,1344]].to_string())
