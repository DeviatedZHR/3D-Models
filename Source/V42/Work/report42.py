from pathlib import Path
import json,os,base64,numpy as np,hashlib
d=Path(__file__).resolve().parents[1]
os.chdir(d)
P=Path('Review')
def j(f):return json.loads(Path(f).read_text('utf8'))
assets={}
def pic(f):
 if f not in assets:assets[f]='data:image/png;base64,'+base64.b64encode((P/(f+'.png')).read_bytes()).decode()
 return f
views=j('Work/views.json')
titles=['正面全身','左 45°','右 45°','侧面','背面','五官','眼睛','鬓发与耳侧','鼻口与下颌','银发与发梢','胸针与衣领','腰后光羽','挥手','行礼','袖口','行礼收束']
cases=[]
for t,v in zip(titles,views):
 cases.append([t+'　F'+str(v['frame']),[pic(g+'/'+v['id'])for g in 'ABC']])
styles=['原始错误底色','V41 临时重烘','V42 正式重烘']
maps=[]
for v,n in [('nose','下颌与嘴角'),('portrait','正面'),('ear','侧脸')]:
 for deg in [-32,73,164]:
  maps.append([n+'　主光 '+str(deg)+'°',[pic('C/'+(v if k=='neutral' and deg==-32 else k+'-'+v+str(deg))) for k in ['original','temporary','neutral']]])
for a,name in [('L','去发诊断　左视角'),('R','去发诊断　右视角')]:
 maps.append([name,[pic('Extra/'+k+a)for k in ['original','temporary','neutral']]])
for f in ['Final','Journal2','Mobile']+['C/lid'+str(i)for i in range(10)]+['Extra/full'+str(i)for i in [719,736,750,758,784,813,844,883,915,1000,1057,1058,1065,1082,1192]]+['Extra/'+kind+q for kind in ('seam','cuff') for q in ('normal','high')]:pic(f)
def image(f,caption):
 return f'<figure><img data-key="{pic(f)}" loading="lazy" alt="{caption}"><figcaption>{caption}</figcaption></figure>'
def table(head,body):
 tr=lambda row,tag:'<tr>'+''.join(f'<{tag}>{x}</{tag}>'for x in row)+'</tr>'
 return '<div class="table"><table>'+tr(head,'th')+''.join(tr(row,'td')for row in body)+'</table></div>'
def imgs(keys,captions):return ''.join(image(k,s)for k,s in zip(keys,captions))
B=j('Eyes/native/bench.json');C=j(P/'same.json');R=j(P/'longrun.json');E=j('Eyes/measurement.json')
rows=np.array([r[:6]for r in R['marks'][20:]])
assert len(rows)>3000
gpu=np.array(R['gpu'][20:]);fps=1000/rows[:,0].mean()
heap=np.array(R['heap'])/1e6
st=R['stats'];A=st['assets']
src=sum(x.stat().st_size for x in (*list(Path('Site/src').glob('*')),*map(Path,['Site/vendor/three.js','Site/start.js','Site/studio.css','Site/index.html'])))
base=A['bytes']+st['textureTransfers']+src
offline=sum(Path('Site/'+f).stat().st_size for f in ['start.js','studio.css','index.html','offline/core.js','offline/boot.js'])
def stats(v):
 return ['%.2f'%x for x in [np.mean(v),*np.percentile(v,[50,95,99])]]
curve=' '.join(f'{i*12:.1f},{122-x:.1f}'for i,x in enumerate(heap))
metrics=table(['本机互动测试 · 毫秒','平均','P50','P95','P99'],[[key]+stats(vals)for key,vals in [('绘制间隔',rows[:,0]),('JS 整步 · 包括动画与提交',rows[:,1]),('骨骼和形态 · 已计入整步',rows[:,3]),('GPU · 异步查询',gpu)]])
def cmp(label,t,a,sub,first):
 return [label,'%.0f'%first,'%.2f'%np.mean(a),'%.2f'%np.mean(sub),'%.2f'%np.mean(t),'%.2f'%np.percentile(t,95),'%.2f'%np.percentile(t,99)]
tt=table(['768 × 930 · 毫秒','首次同步','动画','含提交','含 GPU 回读','P95','P99'],[cmp('B　原生 V41',B['timings'],B['animation'],B['submission'],B['firstPaint']),cmp('C　Three.js',*np.array(C['marks']).T,C['firstPaint'])])
def eye(key,title):
 a=E[key]['L']['base'];b=E[key]['R']['base']
 return [title,'%.4f'%a['sag_mm'],'%.4f'%b['sag_mm'],'%.2f'%a['aperture_mm'],'%.2f%%'%a['iris_pct']]
et=table(['F1 · 毫米','左弓高','右弓高','中央开度 · 左','虹膜露出 · 左'],[eye(k,t) for k,t in zip(['V34','40master','42master','42game'],['V34 艺术基准','V40 制作母版','V42 制作母版','V42 运行版'])])
tpl=(d/'Work/summary.in').read_text('utf8')
replace={'FPS':f'{fps:.2f}','BASE':f'{base/1e6:.3f}','OFF':f'{offline/1e6:.3f}','TIME':f"{R['watch']/1000:.1f}",'NFRAMES':str(len(rows)),'COST':metrics,'TT':tt,'ET':et,'HEAP':f'{min(heap):.1f}–{max(heap):.1f}','CURVE':curve,'SCREENS':imgs(['Final','Journal2'],['角色展厅 · 桌面','模拟主页 · 靠右悬浮']),'SMALL':image('Mobile','两个 392 × 852 的桌面浏览器视口，未测手机硬件'),'DETAIL':imgs(['Extra/'+k+q for k in ['seam','cuff'] for q in ['normal','high']],['2K 默认','4K 高清','2K 默认','4K 高清']),'BLINK':imgs(['C/lid'+str(i)for i in range(10)],['闭合 %.1f%%'%(i*12.5) for i in range(9)]+['复睁']),'WALK':imgs(['Extra/full'+str(n)for n in [719,736,750,758,784,813,844,883,915,1000,1057,1058,1065,1082,1192]],['F'+str(n)for n in [719,736,750,758,784,813,844,883,915,1000,1057,1058,1065,1082,1192]]),'ASSET':(P/'asset.html').read_text('utf8'),'TRANSFER':(P/'transfer.html').read_text('utf8'),'CASES':json.dumps(cases,ensure_ascii=False),'MAPS':json.dumps(maps,ensure_ascii=False),'DATA':json.dumps(assets)}
for k,v in replace.items():tpl=tpl.replace('@@'+k+'@@',v)
assert '@@' not in tpl
out=d/'基石少女-V42-网页迁移验收.html'
out.write_text(tpl,'utf8')
print(out,len(assets),out.stat().st_size)
print('Web',base,offline,stats(rows[:,0]),stats(gpu))

