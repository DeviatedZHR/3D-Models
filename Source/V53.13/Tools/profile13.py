"""Offline hip section viewer. html() returns one self-contained body fragment."""
from pathlib import Path
from collections import defaultdict
import json

_AUDIT=Path(__file__).resolve().parents[1]/'Audit'

def _path(segs):
    # Join equal sampled endpoints only. Keep any branches and open edges.
    links=defaultdict(list)
    for i,(a,b) in enumerate(segs):
        links[tuple(a)].append(i)
        links[tuple(b)].append(i)
    used=set()
    def xy(p):
        return ' '.join(str(int(x)) if x==int(x) else str(x) for x in p)
    parts=[]
    for p in sorted(links,key=lambda q:len(links[q])==2):
        for first in links[p]:
            if first in used:continue
            k=first;pt=p
            parts.append('M'+xy(pt))
            while k is not None:
                used.add(k)
                a,b=segs[k]
                pt=tuple(b) if tuple(a)==pt else tuple(a)
                parts.append('L'+xy(pt))
                k=next((i for i in links[pt] if i not in used),None)
    return ''.join(parts)

def _panel(current):
    data={}
    for tag in ['Z1',current,'X','D']:
        q=json.loads((_AUDIT/(tag+'sections.json')).read_text('utf8'))['sections']
        data[tag]={f:{axis:{n:_path(segs) for n,segs in layers.items()} for axis,layers in cuts.items()} for f,cuts in q.items()}
    assert all(set(q)==set(map(str,range(144,171))) and len(q['160'])==20 for q in data.values())
    return _UI.replace('__PFCUR__',current).replace('__PFDATA__',json.dumps(data,separators=(',',':')))

def html():
    return _panel('A1')

_UI=r"""
<div id="pf-profile"></div>
<script>
(()=>{
'use strict';
const pfCur='__PFCUR__',pfData=__PFDATA__;
const pfRoot=document.getElementById('pf-profile').attachShadow({mode:'open'});
const pf=s=>pfRoot.querySelector(s);
pfRoot.innerHTML=`
<style>
:host{display:block;max-width:1150px;margin:0 auto;color:#19354a;font:14px/1.5 "Microsoft YaHei UI","PingFang SC",system-ui,sans-serif;--pfline:#d6e1e5;--pfg:#16685c;--pfmut:#586f80}
*{box-sizing:border-box}
.pf-box{border:1px solid var(--pfline);border-radius:13px;background:white;overflow:hidden;min-width:0}
.pf-row{display:flex;align-items:center;flex-wrap:wrap;gap:7px}
.pf-space{justify-content:space-between}
.pf-block{padding:12px 15px}
.pf-controls{margin-bottom:11px}
.pf-controls .pf-row{gap:5px}
.pf-panel{display:grid;grid-template-columns:minmax(0,1fr) 264px;gap:11px;align-items:start}
button,select{cursor:pointer;color:inherit;background:#fff;border:1px solid #cfdbdf;font:inherit;border-radius:7px;padding:5px 11px;min-height:33px}
select{font-variant-numeric:tabular-nums;padding-right:7px}
button:hover,select:hover{background:#f1f7f6;border-color:#95b9b1}
button[aria-pressed="true"]{background:var(--pfg);color:#fff;border-color:var(--pfg)}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid #319c8a;outline-offset:2px}
button:disabled{opacity:.45;cursor:default}
input{margin:0;accent-color:var(--pfg);cursor:pointer}
input[type=checkbox]{width:15px;height:15px;flex:none}
.pf-caption{font-size:12px;color:var(--pfmut);line-height:1.65}
.pf-plot{display:block;width:100%;background:#fff;cursor:grab;touch-action:none;user-select:none}
.pf-plot:active{cursor:grabbing}
.pf-plot text{font-size:12px;fill:#536d7d;paint-order:stroke;stroke:white;stroke-width:3px;stroke-linejoin:round;font-variant-numeric:tabular-nums}
.pf-plot .pf-cut{fill:none;stroke-linecap:round;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.pf-meta{background:#f6f9fa;border-bottom:1px solid #e3ebef;font-size:13px;padding:9px 14px}
.pf-meta span:last-child{font-size:12px;font-variant-numeric:tabular-nums;color:var(--pfmut)}
.pf-seek{border-top:1px solid #e2e9ed;padding:10px 15px 8px}
.pf-seek input{flex:1;min-width:96px}
.pf-seek button{padding:4px 9px;margin:0}
.pf-seek span{min-width:42px;font-weight:bold;color:var(--pfg);font-variant-numeric:tabular-nums}
.pf-notes{margin:9px 2px 0}
.pf-layerGroup{border-top:1px solid #e5ecef;margin-top:9px;padding-top:8px;display:grid;grid-template-columns:1fr 1fr;gap:6px 5px}
.pf-layerGroup b{font-size:13px;grid-column:1/-1}
.pf-layerGroup label{display:flex;align-items:center;gap:6px;font-size:13px;cursor:pointer}
.pf-layerGroup label.pf-wide{grid-column:1/-1}
.pf-layerGroup label:has(input:disabled){opacity:.45;cursor:default}
.pf-layerGroup i{width:20px;border-top:3px solid;flex:none}
.pf-guide{margin:8px 0 0}
.pf-chart{min-width:0}
.pf-shell{background:#f0f4f7;padding:9px;border-radius:15px}
@media(max-width:850px){.pf-panel{grid-template-columns:minmax(0,1fr)}.pf-box.pf-key{display:grid;grid-template-columns:1fr 1fr;gap:7px 16px}.pf-key>.pf-row,.pf-key>.pf-guide{grid-column:1/-1}.pf-guide{margin:0}}
@media(max-width:520px){.pf-box.pf-key{grid-template-columns:1fr}.pf-shell{padding:4px}.pf-block{padding:9px}.pf-meta{font-size:12px}button,select{font-size:12px;padding:5px 8px}.pf-seek{padding:9px}.pf-plot text{font-size:16px}}
</style>
<div class="pf-shell">
<div class="pf-box pf-row pf-space pf-block pf-controls">
<div class="pf-row">
<button id="pf-x">纵剖</button><button id="pf-z">横剖</button>
<select id="pf-plane" aria-label="选择剖切位置"></select>
</div>
<div class="pf-row">
<button id="pf-fit">全幅</button><button id="pf-front">髋前放大</button><button id="pf-back">后幅放大</button>
<button id="pf-minus" aria-label="缩小">−</button><button id="pf-plus" aria-label="放大">＋</button>
</div>
</div>
<div class="pf-panel">
<div class="pf-chart">
<div class="pf-box">
<div class="pf-row pf-space pf-meta"><b id="pf-state"></b><span id="pf-pos"></span></div>
<svg class="pf-plot" id="pf-svg" viewBox="0 0 840 485" xmlns="http://www.w3.org/2000/svg" aria-label="髋部剖面叠图，横纵轴等比例"></svg>
<div class="pf-seek pf-row">
<button id="pf-prev" aria-label="上一帧">‹</button><span id="pf-no">F160</span>
<input type="range" min="144" max="170" value="160" step="1" aria-label="切换动作帧" id="pf-slider">
<button id="pf-next" aria-label="下一帧">›</button><button id="pf-sit">坐姿 F160</button>
</div>
</div>
<div class="pf-caption pf-notes">沿同一坐标系切取，双髋中心为原点，每格横纵等长。拖动平移，滚轮缩放，双击恢复全幅。<br>F144–170 的每一帧均可切换 10 个纵剖和 10 个横剖。拖动时间条保持剖切位置，线条断开处保留原始切面边界。</div>
</div>
<div class="pf-box pf-block pf-key">
<div class="pf-row pf-space"><b>显示图层</b><button id="pf-reset">恢复默认</button></div>
<div id="pf-legend" style="display:contents"></div>
<div class="pf-caption pf-guide">可选手绘线沿用 Y3 反馈，按原图髋心及 50 mm 方格近似定位，仅作目视参考。小刻、女管理员取各自现有衣层。</div>
</div>
</div>
</div>
`;
const pfSvg=pf('#pf-svg'),pfSlider=pf('#pf-slider'),pfPlane=pf('#pf-plane');
let pfFrame='160',pfAxis='x76.3',pfView='fit',pfCx=0,pfCy=0,pfScale=1,pfDrag=null;
const pfGroups=[
 [pfCur+' · 本轮',pfCur,[['body','人体','#16685c',1],['short','安全裤','#955e9c',0],['lining','腰衬','#dd8d23',1],['dress','白裙','#1c98a2',1],['coat','蓝外衣','#1d4889',1]]],
 ['Z1 · 上版对照','Z1',[['body','人体','#b46228',1],['short','安全裤','#bb8266',0],['dress','白裙','#648f9a',0],['coat','蓝外衣','#576a91',1]]],
 ['参考模型','X',[['X','小刻 · 近身层','#7351a0',1],['Dinner','女管理员 · 内层','#ab495f',0],['Dcoat','女管理员 · 外套','#637888',0]]],
 ['手绘参考 · F160 / X +76.3','guide',[['red','髋前','#e63c4a',0],['green','白裙','#8cb52c',0],['blue','外衣','#039bee',0]]]
];
const pfLayers=[];
for(const [pfTitle,pfTag,pfRows] of pfGroups){
 const pfSet=document.createElement('div');pfSet.className='pf-layerGroup';
 pfSet.innerHTML='<b>'+pfTitle+'</b>';
 for(const [pfName,pfText,pfColor,pfOn] of pfRows){
  const pfSource=pfName.startsWith('D')?'D':pfTag;
  const pfLabel=document.createElement('label');
  if(pfTag==='X')pfLabel.className='pf-wide';
  const pfDash=pfSource==='Z1'?'7 5':(pfSource==='X'||pfSource==='D')?'2 5':pfSource==='guide'?'10 4':'';
  pfLabel.innerHTML='<input type="checkbox"><i style="border-color:'+pfColor+';border-top-style:'+(pfDash?'dashed':'solid')+'"></i>'+pfText;
  const pfCheck=pfLabel.querySelector('input');pfCheck.checked=!!pfOn;pfCheck.onchange=()=>pfDraw();
  pfSet.append(pfLabel);pfLayers.push({pfCheck,pfName,pfColor,pfOn,pfSource,pfDash});
 }
 pf('#pf-legend').append(pfSet);
}
const pfGuide={
 red:[[599,136],[596,161],[591,186],[585,208],[581,234],[578,260],[579,283],[583,312],[593,334],[609,350],[638,362],null,[596,346],[570,347],[544,354],[519,361],[488,366],[461,372],[437,378],[402,386],[365,400],[329,415],[296,430],[264,440]],
 green:[[703,86],[695,109],[694,138],[699,162],[708,184],[725,204],[750,228],[778,248],[802,271],[822,300],[840,332],[856,370],[866,403],[867,439],[864,477],[854,516],[838,554],[817,583],[790,610],[755,636],[716,652]],
 blue:[[716,87],[724,114],[737,143],[750,170],[768,201],[791,227],[812,257],[836,295],[860,331],[884,376],[896,409],[901,448],[896,485],[885,522],[864,564],[840,598],[801,629],[763,652]]
};
function pfTrace(pfPoints){
 let pfMove=true,pfPath='';
 for(const a of pfPoints){if(!a){pfMove=true;continue}
 pfPath+=(pfMove?'M':'L')+((a[0]-714.5)/1.72).toFixed(2)+' '+((463.5-a[1])/1.72).toFixed(2);pfMove=false}
 return pfPath;
}

const pfKeys=Object.keys(pfData[pfCur]['160']);
const pfNameOf=a=>a[0].toUpperCase()+' '+(Number(a.slice(1))>0?'+':'')+a.slice(1)+' mm';
function pfLoadMenu(){
 pfPlane.replaceChildren();
 for(const p of pfKeys.filter(a=>a[0]===pfAxis[0]).sort((a,b)=>Number(a.slice(1))-Number(b.slice(1))))pfPlane.add(new Option(pfNameOf(p),p));
 pfPlane.value=pfAxis;
}
const pfIsX=()=>pfAxis[0]==='x',pfVX=x=>420+pfScale*(x-pfCx),pfVY=y=>242.5-pfScale*(y-pfCy);
const pfPoint=e=>{
 const r=pfSvg.getBoundingClientRect();
 return [(e.clientX-r.left)*840/r.width,(e.clientY-r.top)*485/r.height];
};
const pfWorld=([x,y])=>[pfCx+(x-420)/pfScale,pfCy-(y-242.5)/pfScale];
function pfSetView(mode){
 pfView=mode;
 if(mode==='fit'){
  const pfPts=Object.values(pfData).flatMap(o=>Object.values(o[pfFrame][pfAxis])).join(' ').match(/-?\d+(?:\.\d+)?/g).map(Number);
  let x1=0,x2=0,y1=0,y2=0;
  for(let i=0;i<pfPts.length;i+=2){
   x1=Math.min(x1,pfPts[i]);x2=Math.max(x2,pfPts[i]);
   y1=Math.min(y1,pfPts[i+1]);y2=Math.max(y2,pfPts[i+1]);
  }
  pfCx=(x1+x2)/2;pfCy=(y1+y2)/2;pfScale=Math.min(763/(x2-x1),427/(y2-y1));
 }else if(pfIsX()){
  [pfCx,pfCy,pfScale]=mode==='front'?[-101,65,2.78]:[88,22,1.52];
 }else{
  [pfCx,pfCy,pfScale]=mode==='front'?[0,-108,1.65]:[0,70,1.66];
 }
 pfDraw();
}
function pfDraw(){
 const px=pfIsX(),pg=pfAxis==='x76.3'&&pfFrame==='160';
 pfPlane.value=pfAxis;pfSlider.value=pfFrame;
 pf('#pf-no').textContent='F'+pfFrame;
 pf('#pf-prev').disabled=pfFrame==='144';pf('#pf-next').disabled=pfFrame==='170';
 for(const key of ['fit','front','back','x','z'])pf('#pf-'+key).setAttribute('aria-pressed',String(pfView===key||key===pfAxis[0]));
 const step=[2,5,10,20,25,50,100,200].find(n=>n*pfScale>=40)||500;
 const sx=pfVX(0),sy=pfVY(0),unit=step*pfScale;
 pf('#pf-state').textContent='F'+pfFrame+'  /  '+pfNameOf(pfAxis)+'  ·  每格 '+step+' mm';
 pf('#pf-pos').textContent=px?'← 前方　　上 ↑　　后方 →':'← −X　　后 ↑　　+X →';
 let out='<g stroke="#e4ebef" stroke-width="1">';
 for(let x=sx%unit;x<840;x+=unit)out+='<path d="M'+x+' 0v485"/>';
 for(let y=sy%unit;y<485;y+=unit)out+='<path d="M0 '+y+'h840"/>';
 out+='</g><path d="M'+sx+' 0v485M0 '+sy+'h840" stroke="#bacbd2" stroke-dasharray="4 3"/>';
 function txt(x,y,text,a='start'){out+='<text x="'+x+'" y="'+y+'" text-anchor="'+a+'">'+text+'</text>'}
 if(px&&pfFrame==='160'){
  const z=pfVY(-111.496);
  out+='<path d="M0 '+z+'h840" stroke="#a66e4c" stroke-dasharray="8 5" stroke-width="1.5"/>';
  if(z>20&&z<467)txt(830,z-7,'座面 Z 515 mm','end');
 }
 let n=0;
 for(const {pfSource:tag,pfName:name,pfColor:color,pfCheck:cb,pfDash:dash} of pfLayers.slice().sort((a,b)=>['Z1',pfCur,'D','X','guide'].indexOf(a.pfSource)-['Z1',pfCur,'D','X','guide'].indexOf(b.pfSource))){
  cb.disabled=(tag==='guide'&&!pg);
  if(!cb.checked||cb.disabled)continue;
  const path=tag==='guide'?pfTrace(pfGuide[name]):pfData[tag][pfFrame][pfAxis][name];
  if(!path)continue;n++;
  out+='<path class="pf-cut" transform="translate('+sx+' '+sy+') scale('+pfScale+' '+(-pfScale)+')" d="'+path+'" stroke="'+color+'" stroke-width="'+(tag===pfCur?2.4:tag==='guide'?3.2:2.1)+'" '+(dash?'stroke-dasharray="'+dash+'"':'')+'/>';
 }
 if(!n)txt(420,195,'当前没有可见曲线，请选择图层或切面','middle');
 if(sx>=5&&sx<=835&&sy>=5&&sy<=480){
  out+='<circle cx="'+sx+'" cy="'+sy+'" r="4" fill="#344e63" stroke="white" stroke-width="1.5"/>';
  txt(sx+7,sy-8,'髋心投影');
 }
 for(let i=Math.ceil((-sx+20)/unit);i*unit+sx<824;i++)txt(i*unit+sx,476,i*step,'middle');
 for(let i=Math.ceil((sy-461)/unit);sy-i*unit>18;i++)txt(6,sy-i*unit+4,i*step);
 txt(829,17,px?'Y / Z  ·  mm':'X / Y  ·  mm','end');
 pfSvg.innerHTML=out;
}
function pfChangeAxis(a){
 if(!pfData[pfCur][pfFrame][a])pfFrame='160';pfAxis=a;pfLoadMenu();pfSetView(pfView==='manual'?'fit':pfView);
}
function pfChangeFrame(f){
 pfFrame=String(Math.max(144,Math.min(170,f)));
 const old=pfAxis;
 if(!pfData[pfCur][pfFrame][pfAxis])pfAxis='x76.3';
 if(old!==pfAxis){pfLoadMenu();pfSetView('fit')}else pfDraw();
}
function pfZoom(factor,p=[420,242.5]){
 const [x,y]=pfWorld(p);
 pfScale=Math.max(.45,Math.min(12,pfScale*factor));
 pfCx=x-(p[0]-420)/pfScale;pfCy=y+(p[1]-242.5)/pfScale;pfView='manual';pfDraw();
}
pf('#pf-x').onclick=()=>pfChangeAxis('x76.3');pf('#pf-z').onclick=()=>pfChangeAxis('z33.5');
pfPlane.onchange=()=>pfChangeAxis(pfPlane.value);
for(const v of ['front','back','fit'])pf('#pf-'+v).onclick=()=>pfSetView(v);
pf('#pf-plus').onclick=()=>pfZoom(1.3);pf('#pf-minus').onclick=()=>pfZoom(1/1.3);
pfSlider.oninput=()=>pfChangeFrame(+pfSlider.value);
pf('#pf-prev').onclick=()=>pfChangeFrame(+pfFrame-1);pf('#pf-next').onclick=()=>pfChangeFrame(+pfFrame+1);
pf('#pf-sit').onclick=()=>pfChangeAxis('x76.3');
pf('#pf-reset').onclick=()=>{for(const l of pfLayers)l.pfCheck.checked=!!l.pfOn;pfView='fit';pfChangeAxis('x76.3')};
pfSvg.addEventListener('wheel',e=>{e.preventDefault();pfZoom(Math.exp(-Math.sign(e.deltaY)*.17),pfPoint(e))},{passive:false});
pfSvg.ondblclick=()=>pfSetView('fit');
pfSvg.onpointerdown=e=>{if(e.button!==0)return;pfDrag=[...pfPoint(e),pfCx,pfCy];pfSvg.setPointerCapture(e.pointerId)};
pfSvg.onpointermove=e=>{
 const p=pfPoint(e);
 if(pfDrag){pfView='manual';pfCx=pfDrag[2]-(p[0]-pfDrag[0])/pfScale;pfCy=pfDrag[3]+(p[1]-pfDrag[1])/pfScale;pfDraw()}
 const [x,y]=pfWorld(p);pf('#pf-pos').textContent=(pfIsX()?'Y ':'X ')+x.toFixed(1)+(pfIsX()?'  /  Z ':'  /  Y ')+y.toFixed(1)+' mm';
};
pfSvg.onlostpointercapture=()=>{pfDrag=null};pfSvg.onpointerleave=()=>{if(!pfDrag)pfDraw()};
pfLoadMenu();pfSetView('fit');
})();
</script>
"""
