"""Create interactive light / wireframe viewer from standalone Blender renders. No material or mesh edits."""
from pathlib import Path
import base64,json
R=Path(__file__).resolve().parents[1]
audit=json.loads((R/'Audit/inner15.json').read_text('utf8'))
labels=('B1','C1')
views=[('back','后领与背中','F171','保持原材质，核对肩带后方的深色细线。'),('arm','袖窿近看','F171','后腋弧局部放大。同一排顶点沿身体原三角面微调。'),('wire','袖窿线框','F171','仅给白搭覆上线框。原有拓扑保留，细长三角形仍可见。'),('raise','举臂','F037','举臂后最低点仍有折角，保留原袖窿位置与露肩范围。'),('center','背中线框','F171','后领至上背沿正中连续，未找到断开边。'),('waist','腰裙线框','F171','腰线由原有三角形连接，本轮保持原裙摆与位置。')]
angles=[-65,-32,0,32,65]
for i,a in enumerate(angles):views.append(('lit'+str(i),'侧光 '+str(a)+'°' if a else '正光','F171','等强平行光绕竖轴转动。两版相同的灰模替代材质便于核对明暗。'))
def data(tag,key):
 return 'data:image/webp;base64,'+base64.b64encode((R/'Review'/f'inner{tag}-{key}.webp').read_bytes()).decode()
source={t:{k:data(t,k)for k,*_ in views}for t in labels}
def xy(tag):return ('B1 · V53.14 对照'if tag=='B1'else'C1 · V53.15 本轮')
def stats(tag,i):return f'{audit[tag]["turn"+str(i)][2]:.2f}°'
def rows():
 t=''
 for f,n in [(171,'站姿'),(37,'举臂'),(130,'交臂'),(150,'半蹲'),(160,'坐稳'),(165,'起身')]:
  t+='<tr><td>F'+str(f).zfill(3)+'　'+n+'</td>'+''.join('<td>'+stats(tag,f)+'</td>'for tag in labels)+''.join('<td>'+str(audit[tag]['kinks'+str(f)])+'</td>'for tag in labels)+'</tr>'
 return t
page="""<div id="whiteC1"></div><script>
(()=>{
 const root=document.currentScript.previousElementSibling.attachShadow({mode:'open'});
 const src=__SOURCE__, views=__VIEWS__;
 root.innerHTML=`<style>
 :host{font:15px/1.63 "Microsoft YaHei UI","PingFang SC",sans-serif;color:#173047}
 *{box-sizing:border-box}article{border:1px solid #d8e3e7;background:white;padding:20px;margin-bottom:15px;border-radius:15px}
 h2,h3,p{margin:0}p{margin-top:8px;color:#496172}small{font-size:13px;color:#587185}
 .r{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:10px}
 .apart{justify-content:space-between}button{background:white;cursor:pointer;border:1px solid #bdceda;border-radius:7px;padding:7px 11px;font:inherit;font-size:14px;color:#24475d}
 button.on{background:#12685f;border-color:#12685f;color:white}button:hover{box-shadow:0 0 0 2px #baded7}
 .duo{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:13px}
 .pane{overflow:hidden;border:1px solid #dae2e8;border-radius:12px;background:#edf2f7}
 .pane strong{display:flex;justify-content:space-between;align-items:center;padding:8px 13px;background:#f7fafc}.pane:last-child strong{color:#12564e;background:#dbf0e8}
 .pane img{width:100%;display:block}table{width:100%;font-size:14px;border-collapse:collapse;white-space:nowrap}td,th{padding:9px;border-bottom:1px solid #dce8ec;text-align:right}td:first-child,th:first-child{text-align:left}
 th{font-weight:500;color:#526779}td:nth-child(3),td:nth-child(5){color:#12685f;font-weight:bold;background:#f0faf7}
 .warn{background:#fff7e9;color:#765622;border-radius:8px;padding:10px 14px;margin-top:13px}
 @media(max-width:690px){article{padding:13px}.duo{grid-template-columns:1fr}button{padding:6px 8px}}
 </style><article><div class="r apart"><h2>内搭裁边与背部明暗</h2><small>白色连衣裙单层检查　·　同姿势与机位</small></div>
 <div id="detail" class="r"></div><div id="lamps" class="r"><button id="cycle">移动光源</button></div>
 <div class="duo"><div class="pane"><strong>B1　V53.14 对照<span></span></strong><img alt="B1 内搭"></div><div class="pane"><strong>C1　V53.15 本轮<span></span></strong><img alt="C1 内搭"></div></div>
 <p id="desc"></p><p>原白裙材质会在 Cut 控制坐标的 |U| 小于 0.00145 时绘制深色缝线。B1 的背中 UV 恰好过零，触发了意外描线。仅对上身 63 个、接腰 8 个面角的 Cut 值作局部调整，保留 Panel 坐标、原材质节点和下摆缝线。切到移动光源，可见灰模背中没有相应的深线。</p>
 <p>以站姿后侧 |X| 小于 10 mm、Y 大于零、Z 高于 1165 mm 的区域检查共享边，两版 157 条边的相邻顶点法线夹角 P95 均为 12.40°。背中轴未检出额外开边，面角法线与对应顶点法线夹角均小于 0.1°。腰裙连接处同样未检出这种法线断开。</p></article>
 <article><h3>双侧袖窿的折角</h3>
 <p>沿原有 514 个边界顶点逐点计算相邻两条边在三维空间内的转向角。角度越大，局部转向越突然。25° 是本轮检查明显折点的观察阈值。站姿裁边顶点位移中位数 0.156 mm，最大约 0.95 mm，外扩厚度属性保持不变。</p>
 <div style="overflow:auto"><table><thead><tr><th>姿势</th><th>B1 P95</th><th>C1 P95</th><th>B1 超 25°</th><th>C1 超 25°</th></tr></thead><tbody>__ROWS__</tbody></table></div>
 <p class="warn">部分袖窿底部仍留有转折，后领近肩的局部起伏在侧光下仍可见。为保留贴身关系，本轮未移动人体、改变法线偏移量或增加补面。六个姿势中，除袖窿边界外的白裙顶点与 B1 坐标一致。</p></article>`
 const el=id=>root.getElementById(id);let timer=null,idx=0;
 const stop=()=>{if(timer)clearInterval(timer);timer=null;el('cycle').textContent='移动光源';};
 function pick(i){idx=i;const [k,name,frame,desc]=views[i];el('desc').textContent=desc;root.querySelectorAll('button[data-i]').forEach((b)=>b.classList.toggle('on',Number(b.dataset.i)===i));root.querySelectorAll('.pane').forEach((p,j)=>{p.querySelector('span').textContent=frame;p.querySelector('img').src=src[j?'C1':'B1'][k]})}
 views.forEach((v,i)=>{const t=document.createElement('button');t.dataset.i=i;t.textContent=v[1];t.onclick=()=>{stop();pick(i)};el(i<6?'detail':'lamps').appendChild(t)});
 el('cycle').onclick=()=>{if(timer){stop();return}pick(6);let d=1;el('cycle').textContent='暂停光源';timer=setInterval(()=>{if(idx>=10)d=-1;if(idx<=6)d=1;pick(idx+d)},560)};
 window.addEventListener('hashchange',stop);pick(0)
})();
</script>"""
(R/'Tools/inner15.html').write_text(page.replace('__ROWS__',rows()).replace('__SOURCE__',json.dumps(source)).replace('__VIEWS__',json.dumps(views,ensure_ascii=False)),'utf8')
poster="""<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;width:1400px;background:#eef3f7;color:#183245;font:23px/1.4 "Microsoft YaHei UI",sans-serif}header{padding:28px 36px;background:#122e42;color:white;display:flex;align-items:center;justify-content:space-between;height:108px}
header b{font-size:39px}em{font-style:normal;color:#a6e2d6;font-weight:bold;letter-spacing:.04em;font-size:24px}main{padding:22px 27px}
.row{display:grid;grid-template-columns:1fr 1fr;gap:18px}h2{padding:12px 20px;border-radius:12px;background:white;font-size:30px;margin:0}h2+ h2{background:#cae9e3;color:#12635b}
section{margin-top:16px;padding:12px 16px 15px;background:white;border:1px solid #dbe5eb;border-radius:15px}
h3{display:flex;align-items:center;justify-content:space-between;margin:0 2px 10px;font-size:27px}h3 span{font-size:21px;color:#496477;font-weight:normal}
img{display:block;width:100%;border:1px solid #d4dfe5;border-radius:10px;background:#e6edf3}
footer{color:#3e5c70;margin:13px 8px;line-height:1.6;font-size:23px}
</style><header><b>内搭裁边与后领</b><em>基石少女　 /　 V53.15　　06</em></header><main><div class="row"><h2>V53.14　·　B1 对照</h2><h2>V53.15　·　C1 本轮</h2></div>"""
for k,title,small in [('back','站姿后领　/　原材质','背中自动描线已移除，原材质节点保留'),('arm','后腋弧　/　放大','袖窿转角 P95　'+stats('B1',171)+' → '+stats('C1',171)),('wire','相同位置　/　线框','边界沿原三角面细调，未加面'),('raise','举臂 F037　/　后腋','仍有 11 处转角大于 25°，下方最明显')]:
 poster+=f'<section><h3>{title}<span>{small}</span></h3><div class="row">'+''.join('<img src="'+source[t][k]+'">' for t in labels)+'</div></section>'
poster+='<footer>除末行外均为 F171。每行左右机位相同。背中细线来自绘缝用的 Cut 坐标，五向光与法线复核未发现沿中线的网格裂口。两侧袖窿共 514 个边界点，站姿位移中位数 0.156 mm，最大约 0.95 mm。</footer></main>'
(R/'Temp/innerPrint.html').write_text(poster,'utf8')

