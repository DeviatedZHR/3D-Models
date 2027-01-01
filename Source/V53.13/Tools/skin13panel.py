"""Z1 and A1 inner-layer armhole review, inline local mesh renders with sampled geometry."""
import base64,json
from pathlib import Path
import cv2
import numpy as np
root=Path(__file__).resolve().parents[1]
views=[(171,'站立右侧'),(37,'举臂侧面'),(130,'交臂侧面'),(160,'坐稳侧面'),(37,'举臂斜后'),(37,'举臂斜前'),(171,'站立左侧')]
def scan(p):
 b=p.read_bytes();src=cv2.imdecode(np.frombuffer(b,'u1'),cv2.IMREAD_UNCHANGED)
 assert src.shape==(712,824,4)
 a=src[:,:,3];labels,m,stats,cent=cv2.connectedComponentsWithStats((a<128).astype('u1'),connectivity=8)
 gaps=[]
 for x,y,w,h,area in stats[1:]:
  if x>0 and y>0 and x+w<a.shape[1] and y+h<a.shape[0] and area>=9:gaps.append([int(u)for u in (x,y,w,h,area)])
 return {'src':'data:image/webp;base64,'+base64.b64encode(b).decode(),'gaps':gaps,'sum':sum(v[-1]for v in gaps)}
def db(write=False):
 report=json.loads((root/'Audit/skin13final.json').read_text('utf8'))
 sub=json.loads((root/'Audit/skin13sub.json').read_text('utf8'))
 assert not sub['errors'] and not report['errors'] and len(sub['frames'])+len(report['frames'])==459
 records=[]
 for j,(f,name) in enumerate(views):
  pic=[scan(root/'Review'/f'skin13{tag}-{j}.webp')for tag in ['Z1','finalA1']]
  records.append(dict(frame=f,name=name,pic=pic,z=report['frames'][str(f)]))
 if write:
  audit=[dict(name=r['name'],frame=r['frame'],Z1=r['pic'][0]['gaps'],A1=r['pic'][1]['gaps']) for r in records]
  print(audit)
  (root/'Audit/skin13alpha.json').write_text(json.dumps(dict(units='px',size=[824,712],method='Alpha <128, 8-connected components, bounded holes with area >=9, [left,top,width,height,count]',views=audit),ensure_ascii=False,indent=2),'utf8')
 return records
def html():
 return frag.replace('__SRC__',json.dumps(db(),ensure_ascii=False,separators=(',',':')))
frag=r"""<div id="skin13host"></div><script>
(()=>{
const root=document.currentScript.previousElementSibling.attachShadow({mode:'open'});
const data=__SRC__;
root.innerHTML=`<style>
*{box-sizing:border-box}
:host{display:block;max-width:1150px;margin:auto;font-family:'Microsoft YaHei UI','Microsoft YaHei',sans-serif;font-size:14px;color:#173047;line-height:1.65;font-variant-numeric:tabular-nums}
article{padding:17px;background:#fff;border:1px solid #d6e2e7;border-radius:13px;margin-bottom:14px}
h2,p{margin:0}h2{font-size:20px}p{font-size:13px;color:#4f687a;margin-top:7px}
.row{display:flex;align-items:center;gap:7px;flex-wrap:wrap}.row h2{margin-right:auto}
#picks{margin:12px 0}
button{font:600 13px 'Microsoft YaHei UI','Microsoft YaHei',sans-serif;cursor:pointer;border:1px solid #c4d5de;background:white;color:#284562;padding:7px 11px;border-radius:7px}
button:hover{border-color:#168075}button.on{background:#11665e;border-color:#11665e;color:white}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:11px}
.pair.big{grid-template-columns:1fr}
.cell{border-radius:11px;border:1px solid #d6e2e7;overflow:hidden;background:#e6edf4}
.cell header,.cell footer{display:flex;flex-wrap:wrap;justify-content:space-between;gap:5px;background:#f5f8fb;padding:8px 14px}
.cell:last-child header{background:#dbf0eb;color:#125c54}
.cell footer{background:#fff;font-size:13px}
.cell footer b{color:#12665c}
.photo{position:relative;background:#c9dbe8;cursor:zoom-in}img{width:100%;display:block}
#pair.dark .photo{background:#1b2d3e}#pair.big .photo{cursor:zoom-out}
.hit{position:absolute;border:1.8px solid #e98d37;border-radius:30%;pointer-events:none;box-sizing:border-box}
#pair:not(.mark) .hit{display:none}
#pair.big img{max-height:none}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid #e5edf2}
th{color:#4b6378;background:#f3f7fa}
th:first-child,td:first-child{text-align:left}
td:last-child{color:#09675e;background:#f1faf7;font-weight:700}
@media(max-width:720px){.pair{grid-template-columns:1fr}article{padding:12px;overflow:auto}td,th{padding:7px 5px}}
</style>
<article><div class="row"><h2>白色内搭 · 侧缘贴合</h2><button id="mark">标出透光处</button><button id="dark" class="on">深色背景</button><button id="big">放大</button></div>
<div class="row" id="picks"></div>
<div class="pair dark" id="pair"></div>
<p>单独显示上身皮肤和白色内搭，隐藏头发、外衣和独立外衣衬片。切换深浅背景，查看领根和袖窿边缘是否能直接透视到背景。原设计露肩区保持开放。</p>
<p>透光检测在各张 824 × 712 像素渲染图上统计被轮廓包围的透明区域，取透明度通道低于 128、八邻接连通且至少 9 个像素的区域。图外连通区域和更细的边缘不计入。</p></article>
<article><div class="row" style="margin-bottom:10px"><h2 id="title"></h2><b>间距中位数 / 最大值　·　mm</b></div>
<table><thead><tr><th>测量位置</th><th>V53.12 · Z1</th><th>V53.13 · A1</th></tr></thead><tbody id="stats"></tbody></table>
<p>上身侧面追踪初姿高度 1205–1365 mm 内两侧的 289 点，袖窿下段另追踪 58 个原有边界点。保留立领外壳，在白搭袖窿边缘至立领下缘加内折贴边，2064 个贴边内端点随身体与既有肩衬运动。</p>
<p>在 172 个整帧中，贴边内端到皮肤或肩衬的最大间距为 0.12031 mm。隔着肩衬单量至皮肤的最大值为 1.11832 mm。另采样 287 个坐起子帧，合计 459 个时刻未检出贴边与身体、肩衬或蓝色外衣的交叉。</p></article>`;
const $=id=>root.getElementById(id);
const fmt=q=>q?q[1].toFixed(3)+' / '+q[3].toFixed(3):'—';
function draw(i){
 const d=data[i],tag='F'+String(d.frame).padStart(3,'0');
 $('pair').innerHTML=d.pic.map((r,z)=>'<div class="cell"><header><b>'+(z?'A1 · 调整后':'Z1 · 对照')+'</b><span>'+tag+'　'+d.name+'</span></header><div class="photo"><img alt="内搭侧缘" src="'+r.src+'">'+r.gaps.map(([x,y,w,h])=>'<i class="hit" style="left:'+((x-9)*100/824)+'%;top:'+((y-9)*100/712)+'%;width:'+((w+18)*100/824)+'%;height:'+((h+18)*100/712)+'%"></i>').join('')+'</div><footer>封闭透光区域<b>'+r.gaps.length+' 处 · '+r.sum+' px</b></footer></div>').join('');
 const v=d.z;const rows=[['上身侧面至皮肤',v.Z1side,v.A1side],['袖窿下段至皮肤',v.Z1rim,v.A1rim],['内折贴边至皮肤',null,v.A1edge],['内折贴边至皮肤或肩衬',null,v.A1stop]];
 $('stats').innerHTML=rows.map(([lab,l,r])=>'<tr><td>'+lab+'</td><td>'+fmt(l)+'</td><td>'+fmt(r)+'</td></tr>').join('');
 $('title').textContent=tag+' · '+d.name;
 [...$('picks').children].forEach((b,j)=>b.classList.toggle('on',i===j))
}
data.forEach((d,i)=>{const b=document.createElement('button');b.textContent=d.name;b.onclick=()=>draw(i);$('picks').append(b)});
for(const id of ['dark','mark','big'])$(id).onclick=()=>{const yes=$('pair').classList.toggle(id);$(id).classList.toggle('on',yes);if(id==='big')$('big').textContent=yes?'并排':'放大'};
$('pair').onclick=e=>{if(e.target.tagName==='IMG')$('big').click()};draw(0)
})();
</script>"""
if __name__=='__main__':
 db(True)
 (root/'Temp/skin13preview.html').write_text('<meta charset="utf-8">'+html(),'utf8')
