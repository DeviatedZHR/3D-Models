"""Build an offline audit player and still comparison index."""
from pathlib import Path
import json,html
p=Path(__file__).resolve().parent
def read(k):return json.loads((p/(k+'.json')).read_bytes())
films=read('films48')
refs={}
for name in ['Seat48','Raw48','Low48','Wrist48','Extra48','Guide48','Audit48','Legacy48']:
 doc=read(name);r=films[name]
 segments={}
 for j,fr in enumerate(doc['frames']):segments.setdefault(fr['id'],j)
 refs[name]=dict(src=r['file'],n=r['n'],segments=segments,title=r['file'].replace('基石少女-V48-','').replace('.mp4',''))
def fig(file,caption):
 return f'<figure><a href="{file}"><img loading="lazy" src="{file}" alt="{caption}"></a><figcaption>{caption}</figcaption></figure>'
cover='Previews/基石少女-V48-坐稳-F064-前视.jpg'
photos=''.join(fig('Previews/'+f.name,f.stem.replace('基石少女-V48-',''))for f in sorted((p/'Previews').glob('*.jpg')))
steady=''.join(fig(f"Stable/frame{i:04}.jpg",f"F{row['frame']:03} · V{row['version']}")for i,row in enumerate(read('Stable48')['frames']))
page="""<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>基石少女 V48 · 镜头复查</title>
<style>
*{box-sizing:border-box}body{margin:auto;background:#101b2c;color:#f6f8fc;font:15px/1.7 system-ui,"Microsoft YaHei",sans-serif;max-width:1210px;padding:26px 4vw 68px}
header,nav,#speeds,.tools{display:flex;align-items:center;gap:9px;flex-wrap:wrap}header{justify-content:space-between;margin-bottom:30px}
a{color:#a7ebde;text-decoration:none}a:hover{text-decoration:underline}b{color:#a7ebde;font:600 14px system-ui;letter-spacing:.16em}
h1{font-size:clamp(24px,3vw,36px);margin:0;line-height:1.35}h2{margin-top:32px;font-size:21px}p,figcaption{color:#c3d2e3}
main{display:grid;grid-template-columns:minmax(0,1fr) 252px;gap:18px;align-items:start}
button,select{background:#1e3046;border:1px solid #344966;color:#e6ecf6;font:inherit;padding:7px 12px;border-radius:7px;text-align:left;cursor:pointer}
button:hover,button[aria-pressed=true]{color:#102137;background:#a7ebde;border-color:#a7ebde}
video,img{display:block;max-width:100%;width:100%;border-radius:10px}video{aspect-ratio:1600/1050;background:#1d2e42}
aside{display:grid;gap:7px}aside button{display:flex;justify-content:space-between}aside span{font:13px/2 system-ui;opacity:.8}
.tools{justify-content:space-between;margin-top:10px}output{font-variant-numeric:tabular-nums;color:#a7ebde}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px}figure{margin:0}figcaption{font-size:14px}
@media(max-width:800px){main,section{grid-template-columns:1fr}header{margin-bottom:16px}aside{grid-template-columns:repeat(auto-fit,minmax(215px,1fr))}}
</style>
<header><b>KEYSTONE　/　48</b><nav><a href="../Site/body.html?layer=full">结构与动作</a> · <a href="../Site/index.html">展厅</a> · <a href="画面逐帧复测.md">显色复测</a> · <a href="实渲抽查.md">目视记录</a> · <a href="index47.html">V47 存档</a></nav></header>
<h1>多层服饰与坐起接触</h1>
<p>真实 Three.js 着装回放，每秒 24 帧。浏览器按时间插值，衣物已离线求解。蓝底为审片背景，画面中不渲染座具。</p>
<main><div><video controls playsinline preload="metadata" poster="__COVER__"></video><div class="tools">
<div id="speeds"><button data-rate=".25">¼×</button><button data-rate=".5">½×</button><button data-rate="1" aria-pressed="true">1×</button>
<button id="prev">前帧</button><button id="next">后帧</button></div><output></output></div><p id="caption"></p></div>
<aside id="files"></aside></main>
<h2>坐稳阶段 · 八个机位</h2><p>每帧左为 V48，右为 V47。首行从正面到右前，次行从左前到后下。点击任意画面打开原图。</p>
<section>__STEADY__</section>
<h2>独立 JPEG · 全装与问题局部</h2>
<p>矮凳 F125 仍在迈步，双手招呼 F001 提供双脚着地的自然站姿。侧移跨身引导由程序生成。新增真人盲测未取得可核实的源文件。</p>
<section>__PHOTOS__</section>
<script>
const movies=__FILMS__,v=document.querySelector('video'),o=document.querySelector('output'),list=document.querySelector('aside')
const q=s=>document.querySelector(s)
let rate=1,current
for(const [id,entry] of Object.entries(movies)){
 const b=document.createElement('button');b.innerHTML=entry.title+'<span>'+entry.n+' f</span>';b.dataset.id=id;list.append(b)
 b.onclick=()=>openFilm(id)
}
const select=document.createElement('select');select.title='跳到轨道';list.append(select)
const direct=document.createElement('a');direct.innerText='打开当前 MP4 ↗';list.append(direct)
function openFilm(id){
 const e=current=movies[id]
 for(const b of list.querySelectorAll('button'))b.setAttribute('aria-pressed',b.dataset.id===id)
 v.src=direct.href=e.src;v.playbackRate=rate
 select.replaceChildren(...Object.entries(e.segments).map(([k,start])=>new Option(k+' · '+(start+1),String(start))))
 select.disabled=select.length<=1
 q('#caption').textContent=id==='Wrist48'?'左侧保留原始腕轨迹，右侧为独立重算的 IK 试验。':id==='Guide48'?'合成跨身测试，起始姿态来自 both。':id==='Legacy48'?'主片 701–1276，转身 1301–1397。不插入时间线空段。':id==='Audit48'?'20 轨的原始样本顺序。包含腕部对照和合成压力动作。':'以画面中的分栏标题辨认版本和机位。'
 status()
}
function status(){
 const i=Math.min(current.n-1,Math.floor(v.currentTime*24+.0001))
 const [k,pos]=Object.entries(current.segments).filter(([k,t])=>t<=i).at(-1)||Object.entries(current.segments)[0]
 select.value=String(pos);o.value=k+'   F'+String(i-pos+(k==='main'?701:k==='turn'?1301:1)).padStart(3,'0')+'　·　'+(i+1)+' / '+current.n
}
function seek(t){v.pause();v.currentTime=(Math.min(current.n-1,Math.max(0,t))+.35)/24}
v.ontimeupdate=status;v.onseeked=status;select.onchange=()=>seek(+select.value)
q('#prev').onclick=()=>seek(Math.floor(v.currentTime*24)-1);q('#next').onclick=()=>seek(Math.floor(v.currentTime*24)+1)
for(const b of document.querySelectorAll('[data-rate]'))b.onclick=()=>{v.playbackRate=rate=+b.dataset.rate;for(const t of document.querySelectorAll('[data-rate]'))t.setAttribute('aria-pressed',t===b)}
openFilm('Seat48')
</script></html>"""
(p/'index.html').write_text(page.replace('__COVER__',cover).replace('__PHOTOS__',photos).replace('__STEADY__',steady).replace('__FILMS__',json.dumps(refs,ensure_ascii=False)),'utf8')
