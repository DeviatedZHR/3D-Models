"""Delivery index built only from successful library receipts and unaltered WebGL JPEGs."""
import base64, json,html
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent;out=p/'Recheck/Receipts'
links={}
for tag in ['core48','corrected48','models48','web48','data48','proofpack48','review48','movies48','jpeg48','standing48']:
 for r in json.loads((p/(tag+'.json')).read_bytes()):
  n=Path(r['name']).name
  links[n]=('https://chatgpt.com/library?file_id='+r['library']+'&account_id=personal',r['name'],r['size'])
h="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>基石少女 V48 · 实渲与交付索引</title>
<style>*{box-sizing:border-box}body{background:#101c2d;color:#eef5ff;margin:auto;max-width:1470px;padding:4vw;font:16px/1.78 "Microsoft YaHei UI",sans-serif}h1{font-size:clamp(27px,3.8vw,48px);font-weight:640;line-height:1.25}h2{margin-top:1.5em}a{color:#86ebdf;text-decoration:none;overflow-wrap:anywhere}a:hover{text-decoration:underline}p{max-width:75ch;color:#c3d1e3}small{color:#9ebbd2}span{color:#f8c796}nav{display:flex;flex-wrap:wrap;gap:1em;border-bottom:1px solid #324765;padding:10px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,458px),1fr));gap:20px}figure{margin:0;background:#172a43;border-radius:12px;overflow:hidden}figure img{width:100%;display:block;cursor:zoom-in}figcaption{padding:9px 16px 15px}summary{cursor:pointer}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:12px}section a{background:#1a3049;display:block;border-radius:7px;padding:13px}dialog{padding:0;border:0;max-width:98vw;background:#101c2d}dialog img{max-width:96vw;max-height:94vh;display:block;cursor:zoom-out}dialog::backdrop{background:#060c18f5}</style>
<header><small>KEYSTONE　 / 　48　　 2026.12.28</small><h1>基石少女　多层服饰与接触</h1><p><span>部分通过</span>　原 13 轨八组风险从 1,160 降至 768 帧，袖衣从 1,110 降至 450 帧。前下直见率 15.20%，仍可见膝缘切入白裙。自动估算座面下后斜下 4.58%，改为场景道具 425 mm 后为 19.56%。腕部 IK 默认关闭。两段新增真人录制缺源，未验证。</p></header>
<nav><a href="#images">13 张完整着装 JPEG</a><a href="#film">7 条回放</a><a href="#docs">实测与同帧</a><a href="#code">独立工程</a></nav>
<h2 id=images>从站姿到起身</h2><p>图像直接嵌入原始 JPEG。单击放大，点击文件名打开对应 Library 文件。链接需以原账号登录。侧移跨身引导为合成测试。</p><div class=grid>"""
def link(n):
 url,_,size=links[n]
 return f'<a target="_blank" rel="noopener" href="{url}">{html.escape(n)}<br><small>{size/1048576:.2f} MiB　↗</small></a>'
for key in ('both-F001','soft-F031','F064-前视','F064-后视','复查-F064','复查-F089','接触-F106','接触-F107','接触-F117','F125','guide-F029','rise-F013','袜筒-F1193'):
 n=next(n for n in links if n.endswith(key+'.jpg'))
 src=base64.b64encode((root/links[n][1]).read_bytes()).decode()
 h+=f'<figure><img alt="{n}" src="data:image/jpeg;base64,{src}"><figcaption>{link(n)}</figcaption></figure>'
h+='</div>'
for code,title,ext in [('film','完整回放与对照',('.mp4',)),('docs','三端、深度及实测报告',('.html','.md')),('code','工程分包',('.blend','.zip'))]:
 h+=f'<h2 id="{code}">{title}</h2>'
 if code=='code':h+='<p>四个 ZIP 解压至同一父目录，两个 Blender 文件放入合并后的 V48。按验收说明执行 Site/restore_http.py 可恢复全部网页资源。完整独立归档已包含所有正式工程文件。</p>'
 h+='<section>'+''.join(link(n) for n in links if n.endswith(ext))+'</section>'
h+='<dialog id=large><img alt="原图"></dialog><script>const d=document.querySelector("dialog");document.querySelectorAll("figure img").forEach(img=>img.onclick=()=>{d.firstChild.src=img.src;d.showModal()});d.onclick=()=>d.close()</script></html>'
(root/'基石少女-V48-交付索引.html').write_text(h,'utf8')
print(len(links),len(h))
