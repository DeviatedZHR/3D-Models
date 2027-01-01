from pm import *
drv=np.load(D/'drv.npz')
def unit(x):return x/np.linalg.norm(x)
for k in 'DX':
 d=dict(np.load(D/f'{k}pose.npz'));p,f,bi,mm,ids,w=[d[j]for j in ('p','f','bi','mm','ids','w')]
 bb=np.unique(f[mm==9])
 print(k,'body section X<=65',len(bb[(abs(p[bb,0])<65)&(p[bb,2]>1220)&(p[bb,2]<1320)]))
 print(k,'body section X<=120',len(bb[(abs(p[bb,0])<120)&(p[bb,2]>1220)&(p[bb,2]<1320)]))
 for s in ['R','U','U50']:
  q=d[s+'q'];dv=[];da=[]
  for idx,side in [(59,'R'),(33,'L')]:
   for joint,i in [('UpperArm_1',idx),('Forearm_1',idx+3)]:
    t=s[0]+side+joint
    tgt=drv[t+'T']-drv[t]
    da.append(np.arccos(np.clip(unit(q[i+3]-q[i])@unit(tgt),-1,1))*180/np.pi)
   dv.append(np.linalg.norm(q[idx+6]-drv[s[0]+side+'Wrist']))
  print(k,s,'angles',max(da),'wrist offset',dv,'shoulder span',np.linalg.norm(q[33]-q[59]))

