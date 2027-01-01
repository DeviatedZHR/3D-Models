from pathlib import Path
import base64,json,subprocess,sys
p=Path(__file__).resolve().parent
subprocess.run([sys.executable,str(p/'measure.py'),'final'],check=True)
data=json.loads((p/'comparison.json').read_text('utf8'))
assert data, 'No matching Blender output frames found'
res="""<!doctype html>
<html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>基石少女 · V35 同机位核对</title>
<style>
body{margin:0;background:#101722;color:#f0f4ff;font:15px/1.65 system-ui,'Microsoft Yahei',sans-serif}
main{max-width:1050px;margin:auto;padding:20px 24px}
header{letter-spacing:.18em;color:#9ae6dc;font-size:12px}
h1{font-size:25px;line-height:1.24;margin:.38em 0}
p{color:#b7c9de;margin:10px 0}
nav{display:flex;gap:9px;flex-wrap:wrap}
button{padding:9px 14px;border-radius:7px;border:1px solid #425578;color:inherit;background:#25334b;cursor:pointer}
button[aria-pressed=true]{background:#9ae6dc;color:#182333}
label{display:flex;justify-content:space-between;margin-top:16px;color:#9ae6dc}
input{width:100%;margin:8px 0 14px;accent-color:#9ae6dc}
figure{position:relative;margin:0 auto;overflow:hidden;background:radial-gradient(ellipse at 50% 36%,#56647d,#303d55 61%,#202c43)}
img{position:absolute;top:0;left:0;height:100%;display:block;max-width:none}
img:first-child{width:100%}i{position:absolute;top:0;bottom:0;width:1px;background:#fffbdd;left:var(--q)}
div{position:absolute;inset:0;clip-path:inset(0 0 0 var(--q))}
</style><main><header>KEYSTONE　／　V35　　WEBGL 2</header><h1>同机位着色对照</h1>
<p>左侧为 Blender Cycles 实渲，右侧为离线网页在 Edge 中的画布截图。拖动滑块查看同一位置。两个画面按原始像素对齐，未单独旋转、缩放或调色。</p>
<nav></nav><label for=bar><span>Blender Cycles</span><span>实时网页</span></label>
<input type=range value=50 id=bar min=0 max=100 step=.2>"""
def img(f):return 'data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode()
for k in ['full','torso','face','right','wing']:
 if k not in data:continue
 d=data[k];w=d['width'];h=d['height']
 a=img(p.parent/'views'/('V35_R' if k=='right' else 'V35')/d['comparison']);b=img(p/(k+'.png'))
 title={'full':'全身','torso':'半身','face':'面部','right':'面部 · 右侧光','wing':'光羽 · 后侧'}[k]
 res+=f"""<section hidden data-title="{title}"><figure style="width:min(100%, {w}px, {w/h*75:.4f}vh);aspect-ratio:{w}/{h}"><img alt="Cycles" src="{a}"><div><img alt="WebGL" style="width:{(w+286)/w*100}%" src="{b}"></div><i></i></figure>
 <p>{title}　·　{w} × {h}　·　不透明区域每通道平均绝对色差 {d['mean_abs_8bit']:.2f} / 255</p></section>"""
res+="""<p>统计仅包含 Blender 不透明度超过 245 / 255 的像素，排除网页左上角和左下角文字区。不同于明度、色相感知指标，该数值仅用于辅助检查。光羽透明区与边缘线需直接目视。实时阴影、环境反光及透明多层仍有差异。</p>
<p>原 PMX 作者　宁嗲我叫那路多　·　仅供个人本地研究，不转载、不商用、不训练。</p></main>
<script>
const sections=[...document.querySelectorAll('section')],bar=document.getElementById('bar'),nav=document.querySelector('nav');
sections.forEach((s,i)=>{let b=document.createElement('button');b.textContent=s.dataset.title;nav.appendChild(b);b.onclick=()=>{sections.forEach((f,j)=>{f.hidden=i!==j;nav.children[j].setAttribute('aria-pressed',i===j)});}});
bar.oninput=()=>document.body.style.setProperty('--q',bar.value+'%');bar.oninput();nav.children[0].click();
</script></html>"""
(p/'comparison.html').write_text(res,'utf8')
print('comparison',list(data))

