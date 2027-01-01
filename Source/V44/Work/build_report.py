from pathlib import Path
import html, json, hashlib,base64,csv,math
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parents[1];p=root/'Work';r=root/'Review'
def load(f):return json.loads((root/f).read_bytes())
plan=load('Work/views44.json');views={v['id']:v for v in plan}
def readychecks():
 a=load('Viz/Master_receipt.json')
 assert a['sha256']==load('Bind/master-QA.json')['sha256']
 assert len(plan)==len(a['frames'])==117
 for k,z in a['frames'].items():
  assert z['png_sha']==hashlib.sha256((r/'Master'/f'{k}.png').read_bytes()).hexdigest() and z['angular_error_deg']<.12
  assert all(z[w]==u for w,u in views[k].items())
def result(name):
 s=(p/'Scratch'/(name+'.out')).read_text('utf8',errors='ignore')
 a=json.loads(html.unescape(s.split('RESULT',1)[1].split('ENDRESULT')[0]));assert a['error']==[],(name,a['error'])
 (r/(name+'.json')).write_text(json.dumps(a,ensure_ascii=False),'utf8')
 return len(a['tests'])
def rgb(f):
 a=np.array(Image.open(f).convert('RGBA'));assert a[:,:,3].max()>128,f
 return a.astype('f')
def measurements():
 out={}
 for v in plan:
  n=v['id'];i,b,c=[rgb(r/k/(n+'.png'))for k in ('Master','B','C')]
  mask=np.minimum(np.minimum(i[:,:,3],b[:,:,3]),c[:,:,3])>=160
  assert mask.any(),n
  out[n]={'frame':v['frame'],'overlap':int(mask.sum()),'mae':[round(float(np.abs(x[mask,:3]-i[mask,:3]).mean()),3)for x in (b,c)]}
  off=r/'OFF'/(n+'.png')
  if off.is_file():
   o=rgb(off);out[n]['on_off']=int((np.abs(c-o).max(axis=2)>8).sum())
 (r/'Alignment.json').write_text(json.dumps(out,indent=1))
 return out
readychecks()
tests={k:result(k)for k in ['sitelab','sitemini','sitefull','siteturn','httpindex','httpmascot']}
metric=load('Review/metrics.json'); data=load('Drape/contacts.json');rows=measurements()
frames=load('Review/trajectories.json')['root']
distance=math.dist(frames[0][1:3],frames[575][1:3])
primary='portrait eye hair coat ribbon front cuff wave bow hairRear collar backlit winghi pin'.split()
avg=np.mean([rows[n]['mae'] for n in primary],0)
print('14 views',avg,'improvement',sum(rows[n]['mae'][1]<rows[n]['mae'][0] for n in primary))
def orbit(path):
 o=json.loads(path.read_bytes())['orderTests'];return {i['frame']:i['eight'] for i in o}
new=orbit(r/'Orbit.json')
if (root.parent/'V43/Wings/Orbit.json').exists():
 old=orbit(root.parent/'V43/Wings/Orbit.json')
 (r/'OldOrder.json').write_text(json.dumps(old))
else:old={int(k):w for k,w in load('Review/OldOrder.json').items()}
vis={x['id']:x['counts']for x in load('Review/Visible.json')['frames']}
print('Visibility',vis['face893'],vis['face1344'],vis['face790'])
keys=['handBoth','handMetal','handTie','handLeg','handPants','sleeveSkirt','cuffSkirt','sleeveMetal','lowerSkirt','skirtLayers','attachedTrim','cuffMount']
titles=['双手 × 前襟和裙片','双手 × 腰饰金属','双手 × 白领巾','双手 × 腿','双手 × 贴身内层','长袖 × 主衣片','阔袖 × 主衣片','袖子 × 腰饰','腿及内层 × 主衣片','裙片各层之间','饰边 × 安装衣片','袖扣 × 袖筒']
fold=load('Drape/fold.json')
def diff(a,b):return f'{(b/a-1)*100:+.1f}%'
perf=''
for i,(a,b) in enumerate(zip(metric['43']['modes'],metric['44']['modes'])):
 assert min(a['duration'],b['duration'])>60
 perf+='<tr><th>'+['全身','半身','面部','伙伴'][i]+f"<small>{a['width']} × {a['height']}</small></th>"
 for k in ['duration','fps','p95','p99','gpu','cpu']:
  perf+=f"<td>{a[k]} → {b[k]}"+(f"<small>{diff(a[k],b[k])}</small>" if k in ['fps','p95']else '')+'</td>'
 perf+='</tr>'
size=lambda k:' → '.join(f'{metric[v][k]/1048576:.2f}'for v in ['43','44'])
def showcounts(q):
 z=vis[q]
 return '、'.join(f'{a} → {b}'for a,b in zip(*z))
orbitText='，'.join(f'第 {f} 帧 {old.get(f,0)} → {new.get(f,0)}'for f in (11,116,272))
replace={'PERF':perf,'TITLE':json.dumps(titles,ensure_ascii=False),'KEY':json.dumps(keys),'DATA':json.dumps(data['v43'] and [data['v43'],data['v44']]),'REG':json.dumps(rows),'EVIDENCE':json.dumps(vis),'ROOT':f'{distance:.4f}','MEAN':f'{avg[0]:.2f} → {avg[1]:.2f}','ORBIT':orbitText,'OLDMAX':str(max(old.values())),'NEWMAX':str(max(new.values())),'DEVICE':metric['44']['device'],'CALLS':str(metric['44']['draw']),'SIZES':'，'.join(k+' '+size(n)+' MiB'for k,n in [('角色资源','asset'),('HTTP 首载','http'),('双击首载','file'),('纹理估算','texture'),('几何缓冲','geometry')]),'HAND1':showcounts('face893'),'HAND2':showcounts('face1344'),'ERROR':f"{max(x[0] for x in load('Review/ContactError.json').values()):.5f}",'WORK':str(tests['sitelab'])+' + '+str(tests['sitemini']),'IMGLIST':json.dumps({g:[x.stem for x in (r/g).glob('*.png')] for g in ['OFF','HD']}),'NAMES':json.dumps(list(views))}
t=(p/'review44.html').read_text('utf8')
for key,val in replace.items():t=t.replace('@@'+key+'@@',val)
pics=[r/d/(n+'.png') for d in ('Master','B','C','OFF','HD')for n in views if (r/d/(n+'.png')).exists()]+[root/'Drape'/('front-'+str(n)+'.png')for n in [1058,1065]]+list((root/'Bind/Game').glob('*.png'))
a={f.relative_to(root).as_posix():f for f in pics}
(r/'Index.html').write_text(t.replace('@@IMAGES@@','{}').replace('@@PACK@@','<a href="../Site/index.html">打开角色 ↗</a>'),'utf8')
embedded={k:'data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode()for k,f in a.items()}
(root/'基石少女-V44-同帧对照与验收.html').write_text(t.replace('@@IMAGES@@',json.dumps(embedded)).replace('@@PACK@@','<small>离线独立版</small>'),'utf8')
print('images',len(a))
