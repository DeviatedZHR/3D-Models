from proxy import *
import csv,json,hashlib
R=base/'Results'
def read(k):
 with (R/(k+'.csv')).open(encoding='utf8')as f:return list(csv.DictReader(f))
def save(k,rows):
 with (R/(k+'.csv')).open('w',newline='',encoding='utf8')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
dense=sorted(read('dense0')+read('dense1'),key=lambda x:float(x['t']))
assert len(dense)==1369 and all(float(x['t'])==i/8 for i,x in enumerate(dense))
assert not any(float(r[k]) for r in dense for k in r if k.startswith('pose_')and k!='pose_vf')
save('subframes',dense)
runs={'baseline':'V54.1 定档','nedoFree':'NeDO · 裙腰固定','nedoG':'NeDO · 引导 30','nedoH':'NeDO · 引导 200','nedoThird':'NeDO · 引导 200 ＋ 中层','ppfFree':'ZOZO · 裙腰固定','ppfG':'ZOZO · 引导 20','ppfH':'ZOZO · 引导 500','ppfS':'ZOZO · 引导 5000','ppfThird':'ZOZO · 引导 5000 ＋ 中层','pose':'局部姿态修正','nedoFull':'NeDO · 全段引导 200'}
def test(k):
 rs=read(k);isfull=k=='nedoFull'
 if not isfull:rs=[r for r in rs if int(r['fr'])>=130]
 def n(*fields):return sum(any(int(r.get(f,0))>0 for f in fields)for r in rs)
 a=dict(np.load(T/('ppf/' if k.startswith('ppf') else '')/(k+'.npz')))if k not in ['baseline','pose']else {}
 return dict(key=k,label=runs[k],frames=len(rs),proxy_layer=n('p_layer')if a else None,proxy_middle=n('p_middle') if a else None,white_blue=n('layer'),blue_middle=n('out_middle'),self_intersection=n('self_in','self_out'),body=n('body'),other=n('decor'),peak=round(max(max(float(r[d+'_max'])for d in ['in','out'])for r in rs),3),seconds=round(float(a['seconds']),2)if a else None)
save('comparison',list(map(test,runs)))
for pre in ['base_','pose_']:
 print(pre,[(k,sum(float(r[k])>0 for r in dense))for k in dense[0]if k.startswith(pre)],min(float(r[pre+'vf'])for r in dense))
tm=np.genfromtxt(R/'timing.csv',names=True,delimiter=',')
print('timings',[np.median(tm['ms'][tm['active']==b])for b in (0,1)])
