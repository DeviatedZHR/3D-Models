"""Package the two exact Blender movies as a self contained offline review."""
import base64
from pathlib import Path
base=Path(__file__).resolve().parents[1]
review=base/'Review'
def encode(p):return base64.b64encode(p.read_bytes()).decode('ascii')
main=review/'基石少女-V55.5-走近与挥手.mp4'
side=review/'基石少女-V55.5-步行固定机位.mp4'
markup="""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>基石少女 · 走近与挥手 | V55.5 N1</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0f1524;color:#edf2ff;font:15px/1.6 "Segoe UI","Microsoft YaHei",sans-serif}main{width:min(1140px,94vw);margin:2vh auto 4vh}
header,nav,.line{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header{justify-content:space-between;margin:0 0 16px}h1{font-size:clamp(21px,2vw,29px);font-weight:550;margin:0;letter-spacing:.08em}
sup,small,footer{color:#a6b5d4}sup{margin-left:8px;font:12px/1.5 "Segoe UI",sans-serif;letter-spacing:.08em}
button{border:1px solid #394464;color:#d6e4ff;background:#1b263e;border-radius:9px;padding:9px 16px;cursor:pointer;font:inherit}
button:hover{border-color:#b8cbff}button[aria-pressed=true]{background:#dae6ff;color:#162545}
section{height:min(71vh,868px);display:grid;place-items:center;overflow:hidden;border:1px solid #2e3950;border-radius:14px;background:radial-gradient(ellipse at center,#29364e,#161e2e)}
video{height:100%;width:100%;min-height:0;object-fit:contain}video[hidden]{display:none}
.line{margin:14px 0;justify-content:space-between}.line nav{gap:6px}.line button{padding:5px 13px}.line small{min-width:10ch}
footer{border-top:1px solid #283751;margin-top:20px;padding-top:14px;font-size:12px}a{color:#c1d4ff}output{color:#b5d8ff;font-variant-numeric:tabular-nums}#step{font-size:14px}
@media(max-width:650px){section{height:min(67vh,125vw)}section.wide{height:53vw}nav{gap:5px}button{font-size:13px;padding:7px 10px}.line button{font-size:13px;padding:6px 9px}header{gap:9px}}
</style></head>
<body><main>
<header><h1>基石少女 <sup>V55.5　/　N1</sup></h1><nav><button id="hero" aria-pressed="true">走近与挥手</button><button id="fixed" aria-pressed="false">侧面固定机位</button></nav></header>
<section id="stage">
<video id="main" muted loop autoplay playsinline controls preload="auto" aria-label="跟拍全身与挥手" src="data:video/mp4;base64,MAIN_MOVIE"></video>
<video id="side" muted loop playsinline hidden controls preload="auto" aria-label="固定机位五步前行" src="data:video/mp4;base64,SIDE_MOVIE"></video>
</section>
<div class="line"><nav id="poses"><button data-f="0">站立</button><button data-f="22">迈步</button><button data-f="43">换步</button><button data-f="76">停稳</button><button data-f="105">挥手</button><button data-f="166">收手</button></nav>
<nav id="step"><button id="prev" aria-label="上一帧">−1 帧</button><output id="clock">F360</output><button id="next" aria-label="下一帧">+1 帧</button><button id="speed">慢放 ½×</button></nav></div>
<footer>动作改编自 <a href="https://github.com/rai-opensource/hold">HOLD</a> · RAI Institute 与 Boston Dynamics · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>　/　<a href="https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset">© 2022 Bandai Namco Research Inc.</a> · <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a><br>五步行走与右手挥手经过选段、骨架重定向、接触和节奏调整。含挥手的版本仅供非商业使用。</footer>
</main>
<script>
const $=id=>document.getElementById(id),a=$('main'),b=$('side'),poses=Array.from($('poses').querySelectorAll('button'));
let v=a,rate=1;
function index(){return Math.min(v===a?171:79,Math.max(0,Math.floor(v.currentTime*24+.001)))}
function jump(i){v.pause();v.currentTime=(Math.min(v===a?171:79,Math.max(0,i))+.12)/24}
function mode(q){
 if(v===q)return;
 let n=index(),play=!v.paused;v.pause();v.hidden=true;v=q;v.hidden=false;v.playbackRate=rate;
 $('stage').classList.toggle('wide',v===b);
 $('hero').setAttribute('aria-pressed',v===a);$('fixed').setAttribute('aria-pressed',v===b);
 poses.forEach(t=>t.hidden=v===b&&Number(t.dataset.f)>79);
 jump(n>79?0:n);if(play)v.play().catch(()=>{});
}
$('hero').onclick=()=>mode(a);$('fixed').onclick=()=>mode(b);
poses.forEach(t=>t.onclick=()=>jump(Number(t.dataset.f)));
$('prev').onclick=()=>jump(index()-1);$('next').onclick=()=>jump(index()+1);
$('speed').onclick=()=>{rate=rate===1?.5:1;v.playbackRate=rate;$('speed').textContent=rate===1?'慢放 ½×':'原速 1×'};
function clock(){$('clock').textContent='F'+(360+index());requestAnimationFrame(clock)}
clock()
</script></body></html>"""
html=markup.replace('MAIN_MOVIE',encode(main)).replace('SIDE_MOVIE',encode(side))
(review/'基石少女-V55.5-动作预览.html').write_text(html,'utf8')
