"""Build the offline comparison and independently compare exposed pixels with native V50."""
from pathlib import Path
import json, csv, hashlib, html, sys
import numpy as np
import cv2
from cameras import B,SHOTS
from rays import run as rays
from replay import digest
def read(f):return json.loads(f.read_bytes())
def pixels(p):return cv2.imdecode(np.fromfile(p,dtype=np.uint8),cv2.IMREAD_COLOR)
def seq(values):return ' / '.join(map(str,values)) if values else '—'
labels=['基础蒙皮','姿态修正后','接触修正后']
names={'guide':'跨身引导','left':'左转','seat':'矮凳坐起','legacy':'历史挥手','overhead':'双腕过头','young':'青春步行','bend':'弯腰','happy':'开心鞠躬','soft':'柔和步行'}
def title(key):
 a,b=key.split('-');return names.get(a,a)+' F'+b
def picture(file,caption):
 q='Stills/'+file
 return '<figure><a href="'+q+'"><img loading="lazy" alt="'+caption+'" src="'+q+'"></a><figcaption>'+caption+'</figcaption></figure>'
def make():
 D=B/'Stills';frames=B.parent/'Frames'
 data={k:read(D/(k+'.json')) for k in SHOTS if (D/(k+'.json')).is_file()}
 checks=[];exposure=[];stats=[];evidence={}
 for k,blob in data.items():
  assert digest(frames/(k+'.npz'))==blob['inputDigest'],k
  for rec in blob['samples']:
   assert rec['triangles']==157598 and np.isfinite(rec['gap'])
   stage=rec['stage']
   file=k+'-'+stage+'.jpg'
   assert (D/file).stat().st_size>10240
   evidence[file]=digest(D/file)
   a=np.array(rec['eight'])[:,2:].sum(0).tolist()
   for row in rec['eight']:exposure.append([k,stage,*row])
   stats.append([k,stage,rec['triangles'],rec['calls'],rec['gap'],rec['left'],rec['right'],*a,seq(rec['tests']),seq(rec['patch']),seq(rec['broad']),seq(rec['lining']),rec['shoulder']])
   if rec['tests']:
    file2=k+'-'+stage+'-id.png'
    evidence[file2]=digest(D/file2)
    if stage.startswith('old'):
     pk=B/'Native'
     original=next(x for x in read(pk/(k+'.json'))['samples'] if x['stage']==stage)
     assert original['tests']==rec['tests']
     aa=pixels(pk/file);bb=pixels(D/file)
     assert aa.shape==bb.shape==(790,860,3)
     checks.append(dict(frame=k,stage=stage,probes=original['tests'],native_patch=original['patch'],packet_patch=rec['patch'],native_broad=original['broad'],packet_broad=rec['broad'],changed_id_pixels=int(np.any(pixels(pk/file2)!=pixels(D/file2),axis=-1).sum()),mean_abs_rgb=float(cv2.absdiff(aa,bb).mean())))
 assert len(checks)==6
 def table(name,head,items):
  with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(head);w.writerows(items)
 table('visibility.csv',['frame','layer','triangles','draws','max231_mm','mainL','mainR','eightL','eightR','probeIDs','localBodyPixels','wideBodyPixels','wideLiningPixels','neckShoulderPixels'],stats)
 table('angles.csv',['frame','layer','yaw','pitch','L','R'],exposure)
 validation={'device':next(iter(data.values()))['device'],'inputDigest':{k:v['inputDigest']for k,v in data.items()},'control':checks,'images':evidence}
 (D/'controls.json').write_text(json.dumps(validation,ensure_ascii=False,indent=1),'utf8')
 focus={k:{r['stage']:r['nearby'] for r in blob['samples']} for k,blob in data.items() if k in ('seat-107','overhead-026') and 'nearby' in blob['samples'][0]}
 if len(focus)==2:
  (D/'detail.json').write_text(json.dumps(focus,indent=1),'utf8')
 rays(verbose=False)
 head="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>V50.1 · 服装分层复拍</title>
<style>body{margin:0;color:#102f50;background:#ebf1f6;font:16px/1.7 system-ui,"Microsoft YaHei",sans-serif}main,header>div{max-width:1360px;width:93%;margin:auto}header{padding:32px 0;background:#112d4b;color:#fff}header a{display:inline-block;color:#9ceade;margin-right:21px}h1{font-size:clamp(24px,4vw,46px);margin:.2em 0}h2{font-size:26px;margin:1.4em 0 .35em}h3{font-size:18px;margin:1em 0 .5em}small{color:#4d7394;font-weight:400}a{color:#0a6389}img{display:block;width:100%}figure{margin:0}section{margin:24px 0}figcaption{padding:6px 10px;background:white;text-align:center;font-weight:600}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-bottom:8px}.board{display:grid;grid-template-columns:1fr 1fr;gap:12px}details{padding:.7rem 1rem;background:#fff}summary{cursor:pointer}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:15px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:6px 12px;background:#fff;border-bottom:1px solid #dbe4ef}th:first-child,td:first-child{text-align:left}th{background:#16395c;color:#fff}tr:nth-child(n+5) td{background:#e5f6f4}.alert{color:#8a401c}footer{padding:2em 0 5em}@media(max-width:640px){.grid,.board{grid-template-columns:1fr}h2{font-size:20px}}</style>
<header><div>KEYSTONE　/　V50.1　　候选复拍<h1>后腋、袖根与内搭</h1><p>同一动作的基础蒙皮、姿态和最终接触。画面可单击查看原图。</p>"""
 out=[head,''.join('<a href="#'+k+'">'+title(k)+'</a>' for k in data),'</div></header><main>']
 if (D/'layers.jpg').is_file():
  out+=['<h2>代表帧</h2><div class="board">',picture('layers.jpg','实际材质 · 体表像素')]+([picture('triplet.jpg','母版、游戏版和 Three.js')] if (D/'triplet.jpg').is_file()else[])+['</div>']
 out.append('<h2>口径与边界</h2><p>每组上排是 V50，下排是 V50.1。网页使用原有 HD 贴图、UV、着色器和照明，以同一骨流驱动机位和光照，直接消费分层世界坐标，937–947 衣片按当前三角面重算法线。候选回放不装载旧衣物接触包。这里不验证实时接触、半帧、完整时间连续性或全库表现。网页回放没有座具，母版和游戏版保留 Blender 场景原凳。</p>')
 out.append('<p>物件 ID 采用 860 × 790 单采样深度缓冲。0972 是连续身体，0938 和 0939 是左右袖，0940 是主衣。保留剔面和深度规则，透明光羽不写深度。跨身 F007 和左转 F063 用固定像素及大小两组矩形检查意外露肤。另保留肩颈区域以核对正常开口。坐标及矩形范围见各帧 JSON。</p>')
 out.append('<p>八向上臂数值为八次 368 × 368 物件 ID 采样之和，顺序为角色本体左、右。仅计沿静置上臂轴 45–250 mm 且分区号为 4–7 的体表。可能包含设计露肤，且边界采样与 V50 抗锯齿色标不同。数值为本次独立重拍，不能与旧版全库汇总混算，也不代表真实穿透深度。</p>')
 out.append('<p>六组 V50 原生轨道对照的探针 ID 全部一致，单张图最大平均色值差为 %.3f / 255。<a href="Stills/controls.json">复拍控制</a>　<a href="Stills/visibility.csv">逐层数据</a>　<a href="Stills/angles.csv">八向明细</a>　<a href="Stills/rays.json">独立射线</a></p>'%max(r['mean_abs_rgb'] for r in checks))
 if len(focus)==2:
  def counts(k,size,oid,old=False):
   return '、'.join(str(focus[k][('old' if old else '')+layer][str(size)].get(str(oid),0))for layer in ['raw','pose','final'])
  out.append('<p class="alert"><a href="Stills/detail.json">局部补查</a>　矮凳 F107 图像坐标 (452.5, 427.5) 的浅色三角区域。以此为中心的 21 × 21 像素区域内，0975 内搭首见数量 V50 三层为 %s，候选三层为 %s。双腕过头 F026 (325.5, 240.5) 周围 41 × 41 区域的浅色窄缝中，候选 0947 首见像素为 %s，0972 为 %s。</p>'%(counts('seat-107',21,975,True),counts('seat-107',21,975),counts('overhead-026',41,947),counts('overhead-026',41,972)))
 for k,blob in data.items():
  c=blob['camera'];out.append(f'<section id="{k}"><h2>{title(k)}　<small>{k} · {c["yaw"]}° / {c["pitch"]}°</small></h2>')
  items=blob['samples']; assert len(items)==6
  for i in [0,3]:
   who='V50' if i==0 else 'V50.1'
   out+=['<div class="grid">']+[picture(k+'-'+r['stage']+'.jpg',who+' · '+labels[j])for j,r in enumerate(items[i:i+3])]+['</div>']
  out.append('<div class="scroll"><table><tr><th>样本</th><th>探针 ID</th><th>局部体表</th><th>扩展体表</th><th>扩展里布</th><th>肩颈体表</th><th>八向上臂 左 / 右</th><th>231 份缝差 mm</th></tr>')
  for i,r in enumerate(items):
   a=np.array(r['eight'])[:,2:].sum(0).tolist()
   out.append('<tr><td>'+('V50.1' if i>=3 else 'V50')+' · '+labels[i%3]+'</td><td>'+seq(r['tests'])+'</td><td>'+seq(r['patch'])+'</td><td class="'+('alert' if any(r['broad']) else '')+'">'+seq(r['broad'])+'</td><td>'+seq(r['lining'])+'</td><td>'+str(r['shoulder'] if r['shoulder']!=None else '—')+'</td><td>'+seq(a)+'</td><td>%.5f</td></tr>'%r['gap'])
  out.append('</table></div>')
  if items[0]['tests']:
   out.append('<details><summary>查看物件 ID 分区。橙色为身体，蓝色为外套，紫色为接条，浅黄为肩顶贴边，青色为 0975 里布。</summary><div class="grid">')
   out+=[picture(k+'-'+r['stage']+'-id.png',('V50.1' if i>=3 else 'V50')+' · '+labels[i%3]) for i,r in enumerate(items)]
   out.append('</div></details>')
  out.append('</section>')
 out.append('<footer>候选回放不构成动态验收放行。八向和物件 ID 数值需与同帧着装图、三维有符号净距共同判断。</footer></main></html>')
 (B/'index.html').write_text(''.join(out),'utf8')
 print('Verified',len(data),'frames x6 layers and x8 views, max mean JPEG channel error',max(r['mean_abs_rgb']for r in checks))
 for k in data:
  print(k,[(r['stage'],r['patch'],r['broad'],r['shoulder'],np.array(r['eight'])[:,2:].sum(0).tolist())for r in data[k]['samples'] if r['tests']or r['stage']in ['oldfinal','final']])
if __name__=='__main__':make()

