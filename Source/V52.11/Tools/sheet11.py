"""Generate one HTML contact sheet with the true projected joints and mesh views."""
from data11 import *
d=bundle()
text=(W/'app11.js').read_text('utf8')
fn='function bones('+text.split('function bones(')[1].split('function card(')[0]
html="""<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:#f3f6fa;color:#162f4b;font:22px "Microsoft YaHei UI",sans-serif}header{display:flex;align-items:center;justify-content:space-between;background:linear-gradient(110deg,#142c4b,#1d4766 65%,#085d60);color:white;padding:0 42px;height:102px}strong{font-size:38px}header span{font-size:22px;color:#c8f4ee}main{padding:22px 36px}.grid{display:grid;grid-template-columns:repeat(7,1fr);gap:11px}.item{background:white;border:1px solid #cfdae5;border-radius:11px;overflow:hidden;text-align:center}.item b{display:block;font-size:21px;line-height:47px}.hot b{background:#dcefeb;color:#075e60}.ref b{background:#ececf8;color:#474169}.plate{background:linear-gradient(#dfe7f0,#f3f6fa 70%,#dce9f1);position:relative;overflow:hidden;line-height:0}.plate img{width:100%;display:block}.plate svg{position:absolute;inset:0;width:100%;height:100%}.item p{margin:10px 0;font-size:19px;line-height:1.52}h2{font-size:26px;margin:0 0 13px;line-height:38px}h2 span{font-size:18px;color:#51687d;font-weight:400;float:right}section{display:grid;grid-template-columns:1fr 1.12fr;gap:22px;margin:22px 0 18px}.cells{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.cells img{height:297px;object-fit:cover}.cells p{font-size:19px}.sit img{object-fit:contain}.tip{font-size:21px;background:#fff;line-height:1.75;padding:13px 23px;border-left:5px solid #128683}small{font-size:18px;color:#4a627c}em{font-style:normal;font-weight:bold;color:#006d70}
#pin .plate{height:297px}#pin .plate img{position:absolute;left:-66%;top:-40.3%;width:232%;height:auto}#pin .item:first-child img{left:-75.18%;top:-265.3%;width:309.33%}.sit .plate{height:297px}.sit .plate img{height:395px;position:absolute;bottom:-14px;width:332px;left:calc(50% - 166px)}</style><header><strong>基石少女　 /　 V52.11　　参考骨架与原版衣裙</strong><span>2 组对照　　 3 组候选　　 2 个参考</span></header>
<main><h2>01　垂臂灰模与关节落点<span>统一颈根标高　·　橙色为角色右侧，青色为左侧　·　单位 mm</span></h2><div class="grid" id="poses"></div>
<section><div><h2>02　坐姿穿衣　·　F160<span>标注人体与白裙相交的帧数</span></h2><div id="sit" class="cells sit"></div></div>
<div><h2>03　胸扣上半环<span>沿亮边检查转向与轮廓</span></h2><div id="pin" class="cells"></div></div></section>
<div class="tip"><em>B3　</em> 采用双参考的主要关节位置。五层腰裙在垂臂时与 A0 对齐，170 帧内未检出人体与白裙相交。白裙右后摆仍有 27 帧自交。<br><small>骨架误差为双侧肩、肘、腕、髋、膝、踝到两位参考对应关节中点的均方根距离。主环外跨以翼展为基准。动作只做几何检查，未解算布料物理。</small></div></main>
<script>const d=/*DOC*/,M=d.m;
 /*FN*/
const names={A0:'A0　原版衣裙',A3:'A3　原参考骨段',B1:'B1　直接试穿',B2:'B2　腰胯适配',B3:'B3　全身适配',D:'女管理员',X:'小刻'}
const card=(n,src,b,s,cl='')=>'<div class="item '+cl+'"><b>'+n+'</b><div class="plate"><img src="'+src+'">'+b+'</div><p>'+s+'</p></div>'
document.getElementById('poses').innerHTML=Object.keys(names).map(k=>card(names[k],'../Review/Study/'+k+'-clay0.webp',bones(k,1,0,650,1120,1870,880),'髋高 '+M[k].m[7].toFixed(1)+'<br>骨架误差 '+d.metrics[k].joints.rms.toFixed(3),k==='B3'?'hot':k.length===1?'ref':'')).join('')
document.getElementById('sit').innerHTML=['A0','B2','B3'].map(k=>card(names[k],'../Review/Studio/'+k+'-pose160.webp','','相交 '+d.contact.summary[k].skin.nonzero+' / 170 帧',k==='B3'?'hot':'')).join('')
document.getElementById('pin').innerHTML=card('《下载（6）》','../References/ref6.png','','外跨约 54–55%')+card('A3　调整前','../Review/Studio/A3-pinmatch.webp','','外跨 55.57%　反向 9 处')+card('B3　调整后','../Review/Studio/B3-pinmatch.webp','','外跨 54.99%　反向 0 处','hot')
</script>""".replace('/*DOC*/',dump(d)).replace('/*FN*/',fn)
(U/'sheet.html').write_text(html,'utf8')
